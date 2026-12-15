# 1. Start from a small official Python image
FROM python:3.13-slim

# 2. All next commands run inside /app in the container
WORKDIR /app

# 3. Install the libraries first (cached if requirements do not change)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Copy the application code
COPY app ./app

# 5. The app listens on port 8000
EXPOSE 8000

# 6. Start the app (0.0.0.0 = accept requests from outside the container)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
