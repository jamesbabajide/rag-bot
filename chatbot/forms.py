from django import forms

class PdfUploadForm(forms.Form):
    pdf_file = forms.FileField(label="Upload PDF")

class QuestionForm(forms.Form):
    question = forms.CharField(label="Your Question", max_length=200)
