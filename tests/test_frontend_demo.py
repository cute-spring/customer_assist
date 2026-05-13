import sys

sys.path.insert(0, '/Users/gavinzhang/ws-ai-recharge-2026/customer_assist')

from fastapi.testclient import TestClient

from app.main import app


def test_demo_ui_served_from_root_with_three_panels():
    client = TestClient(app)
    response = client.get('/')

    assert response.status_code == 200
    html = response.text
    assert 'Customer Assist MVP0+' in html
    assert 'Create Session' in html
    assert 'Load Sample Dialogue' in html
    assert 'Conversation State' in html
    assert 'Agent Assist' in html
    assert 'Debug Trace' in html
    assert '/static/app.js' in html
    assert '/static/style.css' in html


def test_demo_static_assets_are_served():
    client = TestClient(app)

    style_response = client.get('/static/style.css')
    script_response = client.get('/static/app.js')

    assert style_response.status_code == 200
    assert '.dashboard' in style_response.text
    assert script_response.status_code == 200
    assert 'Load Sample Dialogue' not in script_response.text
    assert 'SAMPLE_DIALOGUE' in script_response.text
