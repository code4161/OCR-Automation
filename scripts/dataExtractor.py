import pytesseract
from typing import Optional, Dict
import re
import os
import pdfplumber
from pdf2image import convert_from_path, convert_from_bytes
from io import BytesIO
from datetime import datetime
from flask import g

class DataExtractor:
		def __init__(self, tesseract_path: Optional[str] = None):
				self.poppler_path = ""
				if tesseract_path:
						pytesseract.pytesseract.tesseract_cmd = tesseract_path
				else:
						system_name = os.name
						if system_name == "nt":  # Windows
								pytesseract.pytesseract.tesseract_cmd = "C:/Program Files/Tesseract-OCR/tesseract.exe"
								self.poppler_path = "C:/Users/harih/Downloads/Release-24.08.0-0/poppler-24.08.0/Library/bin" # update crt path 
						elif system_name == "posix":  # Linux/Mac
								pytesseract.pytesseract.tesseract_cmd = "/usr/bin/tesseract"
								self.poppler_path = "/usr/bin"
						else:
								raise EnvironmentError(
										"Unsupported platform. Please specify the Tesseract executable path."
								)

		def extract_text_from_pdf(self, pdf_path: str) -> str:
				"""
				Extract text from a PDF using pdfplumber.
				"""
				with pdfplumber.open(pdf_path) as pdf:
						return "\n".join([page.extract_text() or "" for page in pdf.pages])

		def extract_text_from_pdf_images(self, pdf_path: str) -> str:
				"""
				Extract text from PDF using pytesseract OCR
				"""
				# Convert the PDF to images
				images = convert_from_path(pdf_path, poppler_path=self.poppler_path)
				
				# Use pytesseract to extract text from each image
				ocr_text = ""
				for image in images:
						text = pytesseract.image_to_string(image)
						ocr_text += text + "\n"
				
				return ocr_text

		def extract_data(self, text: str) -> Dict[str, Optional[str]]:
				"""
				Extract data
				"""
				return {
						"Supplier Name": self._extract_supplier_name(text),
						"Invoice Date": self._extract_invoice_date(text),
						"Invoice Number": self._extract_invoice_number(text),
						"Total Amount": self._extract_total_amount(text),
						"ProcessedDataTime": datetime.now()
				}

		def _extract_supplier_name(self, text: str) -> Optional[str]:
				match = re.search(
						r"Shipping Information.*?Name\s+(.+?)\n", text, re.DOTALL | re.IGNORECASE
				)
				full_name = match.group(1).strip() if match else None
				if full_name: 
							actual_name = full_name.split()[-2:]  # Adjusted to get the last name part
							return " ".join(actual_name)
				return full_name

		def _extract_invoice_date(self, text: str) -> Optional[str]:
				match = re.search(r"Invoice Date\s+([\d/]+)", text, re.IGNORECASE)
				return match.group(1).strip() if match else None

		def _extract_invoice_number(self, text: str) -> Optional[str]:
				match = re.search(r"Invoice Number\s+([\w-]+)", text, re.IGNORECASE)
				return match.group(1).strip() if match else None

		def _extract_total_amount(self, text: str) -> Optional[str]:
				matches = re.findall(r"\$\d+(?:,\d{3})*(?:\.\d{2})?", text)
				return matches[-1] if matches else None
		
		def process_file(self, file) -> Dict[str, Optional[str]]:
				file_stream = BytesIO(file.read())
				
				# Use pdf2image to convert the PDF to an image
				images = convert_from_bytes(file_stream.read(),  poppler_path=self.poppler_path)
				
				# Apply OCR 
				ocr_text = ""
				for image in images:
						ocr_text += pytesseract.image_to_string(image) + "\n"
				extracted_data = self.extract_data(ocr_text)
				
				# Save to mongo
				g.db.insert_data(extracted_data)
				print(extracted_data)
				
				# Serialization of response
				extracted_data["ProcessedDataTime"] = str(extracted_data["ProcessedDataTime"])
				if "_id" in extracted_data:
					extracted_data["_id"] = str(extracted_data["_id"])

				return extracted_data
		
if __name__ == "__main__":
		
		dataExtractor = DataExtractor()
		print("Please have your PDF in the 'input' folder")
		input_directory = os.path.abspath(os.path.join(os.getcwd(), "input"))
		pdf_path = os.path.join(input_directory, "sample.pdf")
		if os.path.isfile(pdf_path):
			print("Found samepl in input folder")
		# Convert PDF to image and use tesseract
		ocr_text = dataExtractor.extract_text_from_pdf_images(pdf_path)
		
		# Extract data from the OCR text
		invoice_data = dataExtractor.extract_data(ocr_text)
		print(invoice_data)
