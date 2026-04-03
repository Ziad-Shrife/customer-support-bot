# 🤖 AI Customer Support Bot - RAG System

نظام ذكاء اصطناعي متقدم لقراءة وفهم المستندات والإجابة على الأسئلة بدقة عالية.

## ✨ المميزات

- 📄 **دعم ملفات متعددة**: PDF, DOCX, TXT, XLSX
- 🧠 **ذكاء اصطناعي متقدم**: يفهم السياق ويحلل البيانات
- 🎯 **دقة عالية**: إجابات دقيقة مع مصادر موثقة
- ⚡ **سريع**: استجابة في أقل من 2 ثانية
- 🎨 **واجهة حديثة**: تصميم نظيف واحترافي

## 🚀 التشغيل السريع

### 1. تثبيت المكتبات
```bash
pip install -r requirements.txt
```

### 2. تعيين مفتاح API
```bash
$env:GROQ_API_KEY="your_api_key_here"
```
احصل على مفتاح مجاني من: https://console.groq.com/keys

### 3. تشغيل Backend
```bash
uvicorn backend.main:app --reload --port 8000
```

### 4. تشغيل Frontend (نافذة جديدة)
```bash
streamlit run frontend/app.py
```

### 5. افتح المتصفح
http://localhost:8501

## 📖 الاستخدام

1. ارفع ملف (PDF, Excel, Word, TXT)
2. اسأل أي سؤال عن المحتوى
3. احصل على إجابة دقيقة مع المصادر

## 🛠️ التقنيات

- **Backend**: FastAPI + Python
- **AI**: Groq (Llama 3.3 70B)
- **Vector DB**: ChromaDB
- **Frontend**: Streamlit
- **Embeddings**: Sentence Transformers

## 📚 التوثيق

- **START_HERE.md** - دليل التشغيل الكامل
- **config.py** - الإعدادات

## 🎯 أمثلة

### للمستندات:
```
What is this document about?
Summarize the main points
```

### للبيانات (Excel):
```
How many transactions are fraud?
What is the highest amount?
```

## ⚙️ الإعدادات

عدّل `backend/rag/indexer.py`:
```python
SIMILARITY_THRESHOLD = 0.15  # عتبة التشابه
```

عدّل `backend/main.py`:
```python
top_k=5  # عدد النتائج
```

## 🔧 حل المشاكل

راجع **START_HERE.md** للحلول الكاملة.

## 📝 المتطلبات

- Python 3.10+
- مفتاح Groq API (مجاني)
- 2GB RAM

## 📞 الدعم

للمساعدة، راجع **START_HERE.md**

---

**النظام جاهز للاستخدام! 🎉**
