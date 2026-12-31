# نبيه (Nabeeh) — Agentic AI System

## Project Overview
مشروع **نبيه (Nabeeh)** هو نظام ذكاء اصطناعي متعدد الوكلاء (Multi-Agent AI System) مصمم لمعالجة طلبات المستخدمين عبر مسار قرار واضح ومنظم، مع طبقة حماية مدمجة (Guardrails) لكشف هجمات حقن الأوامر (Prompt Injection) وإخفاء البيانات الشخصية (PII Masking)، ونظام مراقبة لتسجيل أزمنة التنفيذ والأخطاء — مقدّم كمشروع نهائي لأكاديمية سدايا (SDAIA Academy).

## Project Structure
```text
nabeeh-agentic-ai/
├── src/                # منطق الوكلاء، مسار القرار، آليات الحماية والتسجيل
├── tests/              # اختبارات الحالات العادية، المدخلات الخاطئة، الفشل، وحقن الأوامر
├── app.py              # نقطة تشغيل التطبيق الرئيسية
├── requirements.txt    # الاعتمادات والمكتبات المطلوبة
├── .env.example        # نموذج متغيرات البيئة والمفاتيح
└── README.md           # توثيق المشروع
```

## Architecture Diagram
```mermaid
flowchart TD
    U[User / المستخدم] --> G1[Input Guardrails: Prompt Injection & PII Masking]
    G1 --> O[Orchestrator Agent]
    O --> A1[Planner / Router Agent]
    O --> A2[Task Execution Agent]
    O --> A3[Reviewer / Safety Agent]
    A1 & A2 & A3 --> L[Execution Logging & Metrics]
    A3 --> G2[Output Guardrails]
    G2 --> R[Final Response / الاستجابة النهائية]
```

## Workflow Diagram
```mermaid
sequenceDiagram
    participant User as المستخدم
    participant Guard as Guardrails
    participant Orch as Orchestrator
    participant Agents as الوكلاء (3+)
    participant Log as السجلات
    User->>Guard: إرسال الطلب
    Guard->>Guard: فحص Prompt Injection وإخفاء PII
    Guard->>Orch: تمرير الطلب الآمن
    Orch->>Agents: توزيع المهام واتخاذ القرار
    Agents->>Log: تسجيل الزمن والأخطاء
    Agents-->>Orch: النتائج
    Orch-->>User: الاستجابة النهائية
```

## Agents and Their Roles
* **Orchestrator Agent (المنسّق الرئيسي):** يستقبل الطلب بعد فحص الحماية، يوجّهه بين الوكلاء، ويدمج المخرجات لتقديم الاستجابة النهائية.
* **Planner / Router Agent (المخطّط / الموجّه):** يحلّل هدف المستخدم ويقسّم الطلب إلى خطوات واضحة ويحدّد المسار الأنسب للتنفيذ.
* **Task Execution Agent (وكيل التنفيذ):** ينفّذ المهمة المطلوبة بناءً على خطة العمل المحددة ويعيد النتائج الأولية.
* **Reviewer / Safety Agent (وكيل المراجعة والسلامة):** يتحقق من جودة المخرجات ومطابقتها لضوابط الأمان قبل تمريرها إلى طبقة الحماية النهائية (`Output Guardrails`).

## Technologies & AI Tools Used
* **Language:** Python
* **Architecture:** Multi-Agent System with Guardrails (`Prompt Injection` defense & `PII Masking`)
* **Observability:** Execution logging for latency and error tracking
* **Testing:** Automated test suite covering normal cases, empty/invalid inputs, failure recovery, and prompt injection attempts
* **Documentation & Diagrams:** Markdown & Mermaid.js
* **Version Control:** Git & GitHub

## Installation and Setup Instructions
1. استنساخ المستودع:
   ```bash
   git clone https://github.com/sehamalosaimi/nabeeh-agentic-ai.git
   cd nabeeh-agentic-ai
   ```
2. إنشاء وتفعيل بيئة افتراضية (اختياري لكن يُنصح به):
   ```bash
   python -m venv venv
   source venv/bin/activate  # على Windows: venv\Scripts\activate
   ```
3. تثبيت الاعتمادات:
   ```bash
   pip install -r requirements.txt
   ```
4. إعداد متغيرات البيئة:
   * انسخي ملف `.env.example` إلى ملف جديد باسم `.env`.
   * أضيفي المفاتيح المطلوبة داخل ملف `.env`.

## How to Run the Project
* تشغيل التطبيق:
  ```bash
  python app.py
  ```
* تشغيل الاختبارات:
  ```bash
  pytest tests/
  ```

## Future Improvements
* إضافة واجهة مستخدم تفاعلية متقدمة لعرض خطوات تفكير كل وكيل في الوقت الفعلي.
* توسيع قواعد كشف حقن الأوامر (`Prompt Injection`) وإضافة تقييم آلي لجودة الردود.
* ربط نظام السجلات بلوحة مراقبة (Dashboard) لمتابعة الأداء والأخطاء بشكل مرئي.
* دعم تكامل إضافي مع مصادر بيانات خارجية وواجهات برمجية (`APIs`) متعددة.

## SDAIA Academy GitHub Repository Link
* **Repository:** [https://github.com/sehamalosaimi/nabeeh-agentic-ai](https://github.com/sehamalosaimi/nabeeh-agentic-ai)
