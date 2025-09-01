import requests
import os
import httpx 
from IPython.display import display, Markdown,HTML,Image
import google.auth.transport.requests
import json
from google.oauth2 import service_account

appid    = 'agentspace-1753684589429_1753684589429'      #from the agentbuiler app menu
asst     = 'default_assistant'                           #if app is created from the console UI
proj     = 'zhmichael-demo'                              #Project ID
baseurl  = 'https://discoveryengine.googleapis.com/v1alpha'

def get_access_token(keyfile):
  SCOPES = ['https://www.googleapis.com/auth/cloud-platform']
  credentials = service_account.Credentials.from_service_account_file(
   keyfile, scopes=SCOPES)
  request = google.auth.transport.requests.Request()
  credentials.refresh(request)
  return credentials.token


def create_bp_job(q:str):

  access_token = get_access_token("./discovery_sa.json")

  headers = {'Authorization': 'Bearer ' + access_token  + " Content-type:application/json " + f" X-Goog-User-Project:{proj}"}
  
  post_data2= { 
         "query": {
           "text": f"{q}" #explore possible ramifications of some recent changes in the Paris Climate Agreement membership."
           },
         "assist_generation_config":{"modelId":"gemini-2.5-pro"},
         "answer_generation_mode": "research",
         "google_search_grounding_enabled":"TRUE",
         "userMetadata":{"timeZone":"America/New_York"},
         #"assistSkippingMode":"REQUEST_ASSIST",
         }

  togo =  f"{baseurl}/projects/{proj}/locations/global/collections/default_collection/engines/{appid}/assistants/{asst}:streamAssist" 
  result      = requests.post(
      url     = togo,
      data    = json.dumps(post_data2),
      headers = headers)
  
  return result

question = "How can we improve the user experience of our existing mobile banking app to make it more intuitive and user-friendly?"
result = create_bp_job(q=question)
print(result.text)
display(Markdown(result.text))

#NEW grab session info to make a subsequent call to execute the plan
session_info = result.json()[0]['sessionInfo']
sess = session_info['session']
