# نبيه (Nabeeh) — Agentic AI System

نظام ذكاء اصطناعي متعدد الوكلاء مع مسار قرار واضح، وآليات حماية (كشف حقن الأوامر وإخفاء البيانات الشخصية)، وتتبع السجلات وأزمنة التنفيذ — مقدّم لأكاديمية سدايا.

## Architecture Diagram

```mermaid
flowchart TD
    U[المستخدم] --> G1[Guardrails: Prompt Injection & PII Masking]
    G1 --> O[Orchestrator Agent]
    O --> A1[Planner / Router Agent]
    O --> A2[Task Execution Agent]
    O --> A3[Reviewer / Safety Agent]
    A1 & A2 & A3 --> L[Execution Logging & Metrics]
    A3 --> G2[Output Guardrails]
    G2 --> R[الاستجابة النهائية]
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
    Guard->>Guard: فحص حقن الأوامر وإخفاء PII
    Guard->>Orch: تمرير الطلب الآمن
    Orch->>Agents: توزيع المهام واتخاذ القرار
    Agents->>Log: تسجيل الزمن والأخطاء
    Agents-->>Orch: النتائج
    Orch-->>User: الاستجابة النهائية
```

## الوكلاء وآليات الحماية
* **الوكلاء (3+):** منسّق رئيسي (`Orchestrator`) يوجّه الطلب بين التخطيط والتنفيذ والمراجعة.
* **الحماية (`Guardrails`):** كشف ومنع هجمات حقن الأوامر (`Prompt Injection`) وإخفاء البيانات الشخصية (`PII Masking`).
* **المراقبة والسجلات:** تسجيل أزمنة التنفيذ وحالات الفشل والتعافي.

## التشغيل السريع
1. تثبيت الاعتمادات: `pip install -r requirements.txt`
2. إعداد المتغيرات البيئية: نسخ `.env.example` إلى `.env` وإضافة المفاتيح المطلوبة.
3. تشغيل التطبيق: `python app.py`

## هيكل المشروع
* `src/`: منطق الوكلاء، مسار القرار، وآليات الحماية والتسجيل.
* `tests/`: اختبارات الحالات العادية، المدخلات الخاطئة، الفشل، وحقن الأوامر.
* `app.py`: نقطة تشغيل الواجهة/التطبيق.

## الاختبارات والموثوقية
* اختبار حالة عادية
* اختبار إدخال فارغ أو خاطئ
* اختبار حالات الفشل والتعافي
* اختبار هجمات حقن الأوامر (`Prompt Injection`)

