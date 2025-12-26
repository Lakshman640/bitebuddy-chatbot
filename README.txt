# BiteBuddy – AI Food Ordering Chatbot

BiteBuddy is an end-to-end AI-powered food ordering chatbot built using Dialogflow and FastAPI.  
It supports real-time order creation, modification, confirmation, and order tracking with database integration.

---

## Features
- Conversational food ordering using Dialogflow
- Add / remove items dynamically from cart
- Session-based order handling (multi-user support)
- Order confirmation with auto-generated Order ID
- Order tracking using Order ID
- Backend powered by FastAPI
- MySQL database integration
- Webhook-based intent handling

---

## Tech Stack
- Python
- FastAPI
- Dialogflow ES
- MySQL
- REST APIs
- Ngrok (for local webhook testing)
- HTML / CSS (Frontend)

---

##  Architecture
Dialogflow → Webhook (FastAPI) → Session Manager → MySQL Database

---
##  Install these modules


pip install mysql-connector
pip install "fastapi[all]"

OR just run pip install -r backend/requirements.txt to install both in one shot


##  How to Run Locally

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload




## ngrok for https tunneling

1. To install ngrok, go to https://ngrok.com/download and install ngrok version that is suitable for your OS
2. Extract the zip file and place ngrok.exe in a folder.
3. Open windows command prompt, go to that folder and run this command: ngrok http 80000
Expose webhook using ngrok
command: ./ngrok http 8000
Paste HTTPS URL into Dialogflow Fulfillment.
NOTE: ngrok can timeout. you need to restart the session if you see session expired message.

## Directory structure

backend: Contains Python FastAPI backend code
db: contains the dump of the database. you need to import this into your MySQL db by using MySQL workbench tool
dialogflow_assets: this has training phrases etc. for our intents
frontend: website code







