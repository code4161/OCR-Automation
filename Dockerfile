FROM python:3.12-slim

# Install tesseract and required dependencies
RUN apt-get update && apt-get install -y \
	tesseract-ocr \
	poppler-utils \
	libtesseract-dev \
	&& apt-get clean

WORKDIR /app

COPY . /app

RUN pip install --no-cache-dir -r requirements.txt

# Expose port 5000
EXPOSE 5000

# Run Flask
CMD ["flask", "run"]
