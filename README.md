# Deribit Price Tracker

Backend application for collecting and storing cryptocurrency
index prices from Deribit.

## Stack

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- Celery
- Redis
- aiohttp

## Features

- Periodic collection of BTC/USD and ETH/USD index prices.
- Historical price storage.
- REST API for retrieving price data.

## Installation

1. Clone repository.
2. Create virtual environment.
3. Install dependencies:

   pip install -r requirements.txt

4. Configure environment variables in `.env`.

## Running

Start API:

    uvicorn app.main:app --reload

## Documentation

Swagger: http://127.0.0.1:8000/docs