#some changes here - assumes the first step, creating the plan, is done
#now have to include sending session_info as part of payload
import requests
import httpx
import json_stream.httpx
from IPython.display import display, Markdown,HTML,Image
import google.auth.transport.requests
import json
from google.oauth2 import service_account

def get_access_token(keyfile):
  SCOPES = ['https://www.googleapis.com/auth/cloud-platform']
  credentials = service_account.Credentials.from_service_account_file(
   keyfile, scopes=SCOPES)
  request = google.auth.transport.requests.Request()
  credentials.refresh(request)
  return credentials.token

appid    = 'agentspace-1753684589429_1753684589429'      #from the agentbuiler app menu
asst     = 'default_assistant'                           #if app is created from the console UI
proj     = 'zhmichael-demo'                              #Project ID
baseurl  = 'https://discoveryengine.googleapis.com/v1alpha'

#create a payload with the Start research query and session_info
#used down below after the visitor function                                   
q = 'Start research'
sess = 'projects/413417393622/locations/global/collections/default_collection/engines/agentspace-1753684589429_1753684589429/sessions/16276812690510127152'

run_plan_json ={ 
         "query": {
           "text": f"{q}" 
           },
         "assist_generation_config":{"modelId":"gemini-2.5-pro"},
         "answer_generation_mode": "research",
         "google_search_grounding_enabled":"TRUE",
         "userMetadata":{"timeZone":"America/New_York"},
         "session":f"{sess}", #new
         }

access_token = get_access_token("./discovery_sa.json")

headers = {'Authorization': 'Bearer ' + access_token  + " Content-type:application/json " + f" X-Goog-User-Project:{proj}"}

togo =  f"{baseurl}/projects/{proj}/locations/global/collections/default_collection/engines/{appid}/assistants/{asst}:streamAssist" 

#buffers to hold intermediate results
research_text = []
prere_text    = [] #research questions/ans
refs          = [] #references to search etc.
newreport     = []
ans_buff      = [] #hold research_answers
q_buff        = [] #hold questions
textbuff      = '' #a per json element text holder

#as json_stream progresses apply the visitor
def visitor(item, path):

    global newreport, textbuff ,ans_buff, q_buff
    pathindex = path[0] # if ever necessary to track at the path level
    
    #may hold anything - a question, an answer fragment,         
    if 'text' in path:
        textbuff = item
        
    if 'contentKind' in path:
            #if we are in a report we must first print out the last question and its associated answers
        if item == 'RESEARCH_REPORT':
            if len(newreport) == 0: #first report - no more questions or answers - if you don't want to stream the report, comment the prints out
                print(f'In REP:{q_buff[-1]}')
                print('---IN REP-----')
                print(''.join(ans_buff[-1]))
                print('---END REP------')
            newreport.append(textbuff) #add report content
            print(f'Report:{textbuff}')
            textbuff = ''              #clear for next iteration
        if item == "RESEARCH_ANSWER":
                #might be the first answer, if not, then there should be a prior question/answer pair to emit
            if len(ans_buff) > 0:
                    #append and print
                ans_buff.append(textbuff)
            else:
                    #if we hit an new answer, print out prior question/answer - not needed; moved to QUESTION, buffers better
                ans_buff.append(textbuff)
                
        if item == "RESEARCH_QUESTION":
            if len(q_buff) == 0:
                print(f' Q1: {textbuff}')
                q_buff.append(textbuff) 
            else:
                print(''.join(ans_buff)) #since this is not the first question, dump the prior questions answers
                q_buff.append(textbuff)
                print(f'Next Question: {textbuff}')
                textbuff = ''
            
            ans_buff=[] #reset for next list of answers, which breaks when there is a new RESEARCH_QUESTION or a RESEARCH_REPORT contentKind

with httpx.Client() as client, client.stream("POST",url=togo,data=json.dumps(run_plan_json),headers=headers,timeout=60) as r:
    json_stream.httpx.visit(r, visitor)

print("Final Report Follows")
display(Markdown(''.join(newreport)))
