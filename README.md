# OCR Automation for Invoice Processing

Automates extraction of structured data from PDF invoices using OCR (Optical Character Recognition) and stores results in MongoDB.

## Features

- PDF text extraction using pdfplumber
- OCR processing via Tesseract for image-based PDFs
- MongoDB integration for data storage
- Docker containerization support
- Configurable paths for OCR utilities
- Invoice data extraction:
  - Supplier Name
  - Invoice Date
  - Invoice Number
  - Total Amount
  - Processing timestamp

## Prerequisites

- Python 3.9+
- Tesseract OCR 5.0+ ([Windows installer](https://github.com/UB-Mannheim/tesseract/wiki))
- Poppler utils ([Windows binary](https://github.com/oschwartz10612/poppler-windows))
- MongoDB instance (local or cloud)

## Installation

```bash
# Clone repository
git clone https://github.com/your-repo/ocr-automation.git
cd ocr-automation

# Install Python dependencies
pip install -r requirements.txt
```

## Configuration

1. Rename `env.sample` to `.env`
2. Update environment variables:

```
TESSERACT_PATH=C:/Program Files/Tesseract-OCR/tesseract.exe
POPPLER_PATH=/Path/to/poppler-24.08.0/Library/bin
MONGO_URI=mongodb://localhost:27017
DB_NAME=ocr_invoices
COLLECTION_NAME=processed_data
```

## Usage

1. Place PDF files in `/input` directory
2. Run the application:

```bash
python app.py
```

3. Processed data will be:
   - Stored in MongoDB
   - Printed to console
   - Available via API endpoints (if implemented)

## Project Structure

```
.
├── input/              # PDF storage directory
├── scripts/            # Data extraction logic
│   └── dataExtractor.py
├── utils/              # Database utilities
│   └── db.py
├── app.py              # Main application
├── Dockerfile
├── docker-compose.yaml
└── requirements.txt
```

## Docker Setup

```bash
# Build and start containers
docker-compose up --build

# Stop and remove containers
docker-compose down
```

## Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/your-feature`)
3. Commit changes (`git commit -am 'Add some feature'`)
4. Push to branch (`git push origin feature/your-feature`)
5. Open Pull Request
