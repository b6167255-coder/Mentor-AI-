import os

# ביטול אימות SSL באופן גורף עבור כל סוגי התקשורת
os.environ['PYTHONHTTPSVERIFY'] = '0'
os.environ['CURL_CA_BUNDLE'] = ''
os.environ['SSL_CERT_FILE'] = ''

# הגדרות ספציפיות עבור פרוטוקול gRPC של גוגל
os.environ['GRPC_NOT_USE_SYSTEM_SSL_ROOTS'] = 'true'
os.environ['GRPC_DEFAULT_SSL_ROOTS_FILE_PATH'] = ''

from netfree_unstrict_ssl import unstrict_ssl
unstrict_ssl()

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.prebuilt import create_react_agent
from tools import get_github_repo_pull_requests, get_pull_request_files
from print_messages import print_messages

load_dotenv()

model = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash",
    transport="rest"  # <--- זה התיקון הקריטי לעקיפת לולאת ה-SSL בנטפרי
)

# הגדרת הכלים שהסוכן יכול להפעיל
tools = [get_github_repo_pull_requests, get_pull_request_files]

# יצירת הסוכן הנכון
agent = create_react_agent(model, tools=tools)

# הפעלת הסוכן
prompt = """
1. Find the newest open pull request in the repo 'danny-avila/LibreChat'.
2. Once you have its number, fetch the files that were changed in that specific PR.
3. Show me the code patch of the first file that was modified.
"""

result = agent.invoke({"messages": [{"role": "user", "content": prompt}]})

# הדפסת שרשרת הפעולות למסך
print_messages(result["messages"])