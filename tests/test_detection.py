from backend.detection import Detector

def test_predict():
    detector = Detector()
    pred, conf = detector.predict("Your account will expire soon.")
    assert pred in ['phishing', 'legitimate']
    assert 0 <= conf <= 1