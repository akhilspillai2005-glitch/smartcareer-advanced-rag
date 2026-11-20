import os
import httpx
import streamlit as st
from dotenv import load_dotenv
load_dotenv()
st.set_page_config(page_title='SmartCareer RAG', page_icon='🎓', layout='wide')
st.title('SmartCareer · Career Evidence Lab')
st.caption('Individual Phase II project • Python / LangChain / FastAPI')
api = os.getenv('API_URL', 'http://127.0.0.1:8000').rstrip('/')
try:
    health = httpx.get(api + '/health', timeout=10).json()
except Exception:
    st.error('Start the FastAPI backend first. See README.'); st.stop()
if health['auth_mode'] == 'demo':
    st.warning('LOCAL DEMO: fictional accounts and profile fixtures. Not a production login.')
    account = st.sidebar.selectbox('Fictional account', ['student-a','student-b','mentor','admin'])
    token = 'demo-' + account
else:
    st.sidebar.caption('Paste your own Supabase access token for initial testing. Email/password UI is pending.')
    token = st.sidebar.text_input('Access token', type='password')
headers = {'Authorization': 'Bearer ' + token}
if st.session_state.get('identity') != token:
    st.session_state.identity = token
    st.session_state.messages = []
st.sidebar.write('Answer mode:', health['answer_mode'])
st.sidebar.caption(health['retrieval'])
if st.sidebar.button('Check my identity'):
    r = httpx.get(api + '/me', headers=headers, timeout=10)
    st.sidebar.write(r.json())
for item in st.session_state.messages:
    with st.chat_message(item['role']): st.markdown(item['text'])
question = st.chat_input('Ask about Python, SQL, a data analyst roadmap, or career guidance')
if question:
    st.session_state.messages.append({'role':'user','text':question})
    with st.chat_message('user'): st.write(question)
    with st.chat_message('assistant'):
        with st.spinner('Retrieving permitted evidence…'):
            try:
                r = httpx.post(api + '/chat', json={'question':question}, headers=headers, timeout=90)
                r.raise_for_status(); result = r.json()
                st.markdown(result['answer'])
                for source in result['sources']:
                    with st.expander(f"[{source['id']}] {source['title']} · {source['status']}"):
                        st.write(source['excerpt'])
                        if source['url']: st.write(source['url'])
                st.session_state.messages.append({'role':'assistant','text':result['answer']})
            except httpx.HTTPError:
                st.error('Request failed. Check backend configuration or session. No fallback answer was generated.')
