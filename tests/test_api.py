import frontend.app as app

def test_api_predict():
    test_client = app.app.test_client()
    resp = test_client.post('/api/predict', json={'email_text': 'Test email'})
    assert resp.status_code == 200
    data = resp.get_json()
    assert data['prediction'] in ['phishing', 'legitimate']