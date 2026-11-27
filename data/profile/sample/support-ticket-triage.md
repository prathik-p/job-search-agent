# Support Ticket Triage Assistant

- Role: Sole developer
- Dates: Mar 2025 – Jun 2025
- Stack: Python, FastAPI, PostgreSQL, pgvector, OpenAI API, Docker, AWS EC2

## Problem
A 12-person customer support team at a fictional SaaS company spent about 25% of each shift reading new tickets and routing them to the right queue. Misrouted tickets waited an extra 6 hours on average before reaching someone who could answer them. The Support Ticket Triage Assistant was built to classify and route tickets automatically, and to suggest answers from past resolved tickets.

## What I built
- In the Support Ticket Triage Assistant, I built a FastAPI service that receives new tickets by webhook from the helpdesk and classifies each one into 9 queues with an OpenAI model using structured output.
- In the Support Ticket Triage Assistant, I indexed 40,000 resolved tickets in PostgreSQL with pgvector, so that each new ticket shows the 3 most similar past tickets and their resolutions to the agent who picks it up.
- In the Support Ticket Triage Assistant, I added a confidence threshold: tickets the classifier scored below 0.7 went to a human triage queue instead of being routed automatically.
- In the Support Ticket Triage Assistant, I deployed the service with Docker Compose on a single AWS EC2 instance behind Nginx, with GitHub Actions running tests on every push.

## Results
- The Support Ticket Triage Assistant routed 78% of tickets automatically with 94% routing accuracy, measured on a hand-labelled set of 500 tickets.
- Average time from ticket creation to first response fell from 9.5 hours to 3.2 hours in the first month after launch of the Support Ticket Triage Assistant.
- The support team got back about 20 hours per week of triage time after the Support Ticket Triage Assistant went live.

## Skills shown
- Python and FastAPI: the Support Ticket Triage Assistant's webhook API and classification service.
- RAG with pgvector: similar-ticket retrieval over 40,000 resolved tickets.
- LLM structured output: queue classification with a confidence score.
- Evaluation: a 500-ticket labelled set used to measure routing accuracy before and after prompt changes.
- AWS EC2, Docker and GitHub Actions: deployment and CI for the Support Ticket Triage Assistant.
