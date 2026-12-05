# Part (a): Docker image for the CI/CD build failure prediction application

# Python 3.13 matches the version the model was trained with
FROM python:3.13-slim

# Do not write .pyc files; print logs immediately
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Install the Python dependencies first (this layer is cached between builds)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the trained model and the inference script
COPY model.pkl inference.py ./

# Folders for the mounted test data and the prediction results
RUN mkdir -p /input/data /output

# Run the prediction when the container starts
CMD ["python", "inference.py"]
