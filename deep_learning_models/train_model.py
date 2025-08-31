import torch
import pandas as pd
from transformers import DistilBertTokenizer, DistilBertForSequenceClassification, Trainer, TrainingArguments
from sklearn.model_selection import train_test_split
import sys

class PhishingDataset(torch.utils.data.Dataset):
    def __init__(self, texts, labels, tokenizer):
        self.encodings = tokenizer(texts, truncation=True, padding=True, max_length=128)
        self.labels = labels

    def __getitem__(self, idx):
        item = {key: torch.tensor(val[idx]) for key, val in self.encodings.items()}
        item['labels'] = torch.tensor(self.labels[idx])
        return item

    def __len__(self):
        return len(self.labels)

def main():
    if len(sys.argv) > 1:
        dataset_file = sys.argv[1]
    else:
        dataset_file = 'data/phishing_legitimate_sample.csv'
    df = pd.read_csv(dataset_file)
    train_df, val_df = train_test_split(df, test_size=0.2, random_state=42)
    tokenizer = DistilBertTokenizer.from_pretrained('distilbert-base-uncased')
    model = DistilBertForSequenceClassification.from_pretrained('distilbert-base-uncased', num_labels=2)

    train_dataset = PhishingDataset(train_df['email_text'].tolist(), train_df['label'].tolist(), tokenizer)
    val_dataset = PhishingDataset(val_df['email_text'].tolist(), val_df['label'].tolist(), tokenizer)

    training_args = TrainingArguments(
        output_dir='deep_learning_models/results',
        num_train_epochs=3,
        per_device_train_batch_size=16,
        per_device_eval_batch_size=16,
        eval_strategy="epoch",
        save_strategy="epoch",
        logging_dir='deep_learning_models/logs',
        logging_steps=10,
        save_total_limit=2,
        load_best_model_at_end=True,
        metric_for_best_model="eval_loss"
    )
    trainer = Trainer(model=model, args=training_args, train_dataset=train_dataset, eval_dataset=val_dataset)
    trainer.train()
    model.save_pretrained('backend/saved_model')
    tokenizer.save_pretrained('backend/saved_model')

if __name__ == "__main__":
    main()