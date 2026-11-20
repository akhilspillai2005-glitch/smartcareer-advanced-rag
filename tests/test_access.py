from fastapi.testclient import TestClient
from backend.main import app, allowed, Principal, retrieve
c=TestClient(app)
def headers(token): return {'Authorization':'Bearer '+token}
def test_requires_login():
    assert c.post('/chat',json={'question':'python'}).status_code==401
def test_rejects_forged_role():
    assert c.post('/chat',headers=headers('demo-student-a'),json={'question':'python','role':'admin'}).status_code==422
def test_admin_endpoint_denies_student():
    assert c.get('/admin/sources',headers=headers('demo-student-a')).status_code==403
def test_private_documents_filtered_before_retrieval():
    for token in ['demo-student-b','demo-admin']:
        result=c.post('/chat',headers=headers(token),json={'question':'Aster private Python SQL weekly study plan'}).json()
        assert all('Aster' not in s['excerpt'] for s in result['sources'])
def test_assigned_mentor_can_retrieve_fixture():
    result=c.post('/chat',headers=headers('demo-mentor'),json={'question':'Aster private study plan'}).json()
    assert any('Aster' in s['excerpt'] for s in result['sources'])
def test_unknown_question_no_evidence():
    result=c.post('/chat',headers=headers('demo-student-a'),json={'question':'volcanology submarine zirconium'}).json()
    assert result['sources']==[]
def test_unknown_visibility_denied():
    assert not allowed({'visibility':'mystery'},Principal('x',{'admin'}))
