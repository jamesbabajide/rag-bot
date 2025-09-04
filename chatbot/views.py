import os
from dotenv import load_dotenv, find_dotenv
load_dotenv()


# Langchain import
import asyncio
from django.shortcuts import render, redirect, get_object_or_404
from .forms import PdfUploadForm, QuestionForm
from .models import Document
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import CharacterTextSplitter
from langchain.vectorstores import FAISS
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain.chains import VectorDBQA


if os.name=="nt":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

def upload_pdf(request):
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
    if request.method == 'POST':
        form = PdfUploadForm(request.POST, request.FILES)
        if form.is_valid():
            doc = Document.objects.create(file=request.FILES['pdf_file'])
            return redirect('chatbot:ask', doc_id=doc.id)
    else:
        form = PdfUploadForm()
    return render(request, 'chatbot/upload.html', {'form': form})

def ask_view(request, doc_id):
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
    doc = get_object_or_404(Document, pk=doc_id)
    answer = None
    sources = None
    form = QuestionForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        query = form.cleaned_data['question']

        # Load and chunk the PDF
        loader = PyPDFLoader(doc.file.path)
        pages = loader.load()
       
        splitter = CharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
        chunks = splitter.split_documents(pages)
        
        #   Gemini LLM
        llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            temperature=0.2
        )
        # Embed with Gemini
        embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
        vector_store = FAISS.from_documents(chunks, embeddings)
        
        qa_chain = VectorDBQA.from_chain_type(
            llm=llm,
            chain_type="stuff",
            vectorstore=vector_store,
            return_source_documents=True,
            k=4
        )
        result = qa_chain({"query":query})
        
        answer = result["result"]
        sources = result["source_documents"]

    return render(request, 'chatbot/ask.html', {
        'form': form,
        'answer': answer,
        'sources': sources,
        'document': doc,
    })
