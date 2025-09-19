    # Voice-Based Personal Finance Manager

This project is a full-stack starter that allows users to record expenses/income via phone calls or SMS (Twilio) and view/manage transactions in a React dashboard.

## Quickstart
1. unzip and cd into project
2. Edit backend/.env.example and set TWILIO creds and PUBLIC_BASE_URL (use ngrok for local dev)
3. Start services with Docker Compose:
   docker-compose up --build
4. Enter backend container and run migrations & seed:
   docker exec -it <backend_container> python manage.py migrate
   docker exec -it <backend_container> python manage.py seed_demo
5. Configure your Twilio phone number:
   - Voice webhook (HTTP POST): https://<PUBLIC_BASE_URL>/api/voice/
   - Messaging webhook (HTTP POST): https://<PUBLIC_BASE_URL>/api/sms/

## Usage
- Call the number and say: "I spent 20 dollars on groceries" -> a transaction will be created as an expense.
- Send SMS: "spent 12.50 coffee" -> creates an expense and replies with confirmation.

Notes
- Speech parsing is simplistic (regex + keywords). For production, integrate robust NLP or OpenAI.
- Secure endpoints, add auth, and use real DB for production.
