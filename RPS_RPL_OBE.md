# Rencana Pembelajaran Semester (RPS) Berbasis OBE
## Mata Kuliah: Rekayasa Perangkat Lunak

---

### 1. Identitas Mata Kuliah
| Komponen | Keterangan |
| :--- | :--- |
| **Nama Mata Kuliah** | Rekayasa Perangkat Lunak |
| **Kode Mata Kuliah** | IF-RPL-301 |
| **Semester** | Ganjil 2026/2027 |
| **Bobot SKS** | 3 SKS (Teori: 2 SKS, Praktik/Evaluasi: 1 SKS) |
| **Prasyarat** | Algoritma & Pemrograman, Pemrograman Berorientasi Objek (PBO), Basis Data |
| **Platform Evaluasi** | Portal Web Evaluasi & Ujian RPL (Flask + Vercel) |

---

### 2. Deskripsi Singkat Mata Kuliah
Mata kuliah ini membahas prinsip, metode, pemodelan, arsitektur, pengujian, manajemen proyek, dan pemeliharaan perangkat lunak secara sistematis, disiplin, dan terukur. Pembelajaran dirancang berbasis **Outcome-Based Education (OBE)** agar mahasiswa tidak hanya memahami teori, tetapi mampu menganalisis kebutuhan, memodelkan sistem, merancang arsitektur, menguji kualitas, serta mengelola pengembangan perangkat lunak modern.

---

### 3. Capaian Pembelajaran Lulusan (CPL) yang Dibebankan
| Kode | Deskripsi CPL |
| :--- | :--- |
| **CPL-1** | Mampu memahami dan menerapkan konsep dasar ilmu komputer serta rekayasa perangkat lunak secara profesional dan beretika. |
| **CPL-2** | Mampu menganalisis kebutuhan pengguna dan memodelkan sistem perangkat lunak menggunakan notasi standar (UML, DFD, ERD). |
| **CPL-3** | Mampu merancang arsitektur dan mengimplementasikan perangkat lunak yang modular, berkualitas, dan aman. |
| **CPL-4** | Mampu merencanakan, menguji, mengelola konfigurasi/DevOps, serta memelihara proyek perangkat lunak dalam tim. |

---

### 4. Capaian Pembelajaran Mata Kuliah (CPMK)
| Kode | Deskripsi CPMK | CPL Terkait |
| :--- | :--- | :--- |
| **CPMK-1** | Menjelaskan konsep dasar RPL, *Software Crisis*, SDLC, dan berbagai model proses pengembangan perangkat lunak. | CPL-1 |
| **CPMK-2** | Menerapkan metodologi Agile (Scrum, Kanban, XP) serta menyusun dan memvalidasi spesifikasi kebutuhan perangkat lunak (SRS, User Story). | CPL-2 |
| **CPMK-3** | Memodelkan kebutuhan dan struktur sistem menggunakan UML (Use Case, Activity, Class, Sequence, State Machine, Component, Deployment), DFD, dan ERD. | CPL-2 |
| **CPMK-4** | Merancang perangkat lunak berbasis prinsip desain (Coupling/Cohesion, SOLID, DRY, KISS, Design Patterns), arsitektur (MVC, Microservices, REST API), dan menerapkan teknik pengujian (Black-Box, White-Box, TDD). | CPL-3 |
| **CPMK-5** | Mengelola proyek perangkat lunak, version control (Git), CI/CD, Docker, penjaminan mutu (ISO/IEC 25010, CMMI), pemeliharaan, keamanan dasar, dan etika profesi. | CPL-4 |

---

### 5. Pemetaan CPMK ke Instrumen Evaluasi & Bobot Penilaian (OBE)
| Instrumen Evaluasi | Cakupan Materi / CPMK | Jumlah Soal | Durasi | Bobot Nilai |
| :--- | :--- | :---: | :---: | :---: |
| **Tugas 1** | CPMK-1 (Pengantar RPL, SDLC & Model Proses) | 20 soal | 30 menit | 10% |
| **Tugas 2** | CPMK-2 (Agile, Scrum, Kanban, XP & Rekayasa Kebutuhan) | 20 soal | 30 menit | 10% |
| **Tugas 3** | CPMK-3 (Pemodelan UML, DFD & ERD) | 25 soal | 40 menit | 10% |
| **Tugas 4** | CPMK-4 (Desain, Arsitektur & Pengujian Perangkat Lunak) | 25 soal | 40 menit | 10% |
| **UTS** | CPMK-1, CPMK-2, CPMK-3 (Materi Pertemuan 1–7) | 50 soal | 75 menit | 25% |
| **UAS** | CPMK-1 s.d. CPMK-5 (Komprehensif Pertemuan 1–15) | 100 soal | 120 menit | 35% |
| **Total** | **Seluruh CPMK** | — | — | **100%** |

#### Standar Konversi Nilai
| Rentang Skor | Grade | Status |
| :---: | :---: | :---: |
| 85 – 100 | **A** | Lulus |
| 75 – 84,9 | **B** | Lulus |
| 65 – 74,9 | **C** | Lulus |
| 50 – 64,9 | **D** | Tidak Lulus (Batas lulus sistem ≥ 60) |
| < 50 | **E** | Tidak Lulus |

---

### 6. Rencana Pembelajaran Mingguan (Pertemuan 1–16)
| Minggu | Sub-CPMK | Bahan Kajian / Materi | Metode Pembelajaran | Asesmen |
| :---: | :--- | :--- | :--- | :--- |
| **1** | Memahami ruang lingkup RPL dan *Software Crisis* | Pengantar RPL, karakteristik software, *system vs application software*, layer RPL | Ceramah interaktif & diskusi | — |
| **2** | Membedakan model proses klasik dan modern | SDLC, Waterfall, Prototyping, V-Model, RAD, Incremental, Spiral, RUP, Big Bang | Studi kasus & tanya jawab | **Tugas 1** (20 soal) |
| **3** | Menerapkan prinsip Agile & Scrum | Agile Manifesto, Scrum (PO, SM, Dev Team, Daily Scrum, Sprint Review/Retro, Burndown), Kanban, XP | Diskusi & simulasi papan Kanban | — |
| **4** | Mengumpulkan dan menspesifikasikan kebutuhan | Elicitation, Kebutuhan Fungsional & Non-Fungsional, SRS, User Story, INVEST, MoSCoW, Validasi & Traceability | Latihan penulisan SRS & User Story | **Tugas 2** (20 soal) |
| **5** | Memodelkan interaksi fungsional dan alur bisnis | UML: Use Case Diagram (`<<include>>`, `<<extend>>`, aktor, boundary) & Activity Diagram (swimlane, fork/join) | Praktik pemodelan | — |
| **6** | Memodelkan struktur dan perilaku objek | UML: Class Diagram (visibility, multiplicity, aggregation, composition, generalization), Sequence, State Machine, Component, Deployment | Praktik pemodelan | — |
| **7** | Memodelkan aliran data dan basis data | Data Flow Diagram (Context Diagram, Level 0+) dan ERD (entitas, atribut, relasi, PK, relasi M:N) | Latihan studi kasus | **Tugas 3** (25 soal) |
| **8** | **Evaluasi Tengah Semester** | **Materi Pertemuan 1–7 (CPMK-1, CPMK-2, CPMK-3)** | Ujian daring teracak per akun | **UTS** (50 soal) |
| **9** | Menerapkan prinsip desain perangkat lunak | Modularitas, Low Coupling & High Cohesion, SOLID (SRP, OCP), DRY, KISS | Review kode & diskusi | — |
| **10** | Merancang arsitektur dan *design pattern* | Design Patterns (Singleton, Observer, Adapter), MVC, 3-Tier, Microservices, REST API (HTTP methods, stateless) | Studi kasus arsitektur | — |
| **11** | Merancang dan melaksanakan pengujian perangkat lunak | Unit, Integration, System, Acceptance, Black-Box (EP, BVA), White-Box (Cyclomatic Complexity), TDD, Regression, Smoke, Alpha/Beta, Stress | Praktik penyusunan test case | **Tugas 4** (25 soal) |
| **12** | Mengelola proyek perangkat lunak | Triple Constraint (Scope, Time, Cost), WBS, Gantt Chart, Critical Path, COCOMO, Manajemen Risiko, Scope Creep | Studi kasus perencanaan | — |
| **13** | Menerapkan manajemen konfigurasi & DevOps | Version Control (Git, branching, merge, Pull Request), CI/CD, Continuous Delivery vs Deployment, Docker | Demo & praktik Git/CI | — |
| **14** | Mengevaluasi kualitas & memelihara perangkat lunak | SQA, ISO/IEC 25010, CMMI, Code Review, Technical Debt, Code Smell, Refactoring, Pemeliharaan (Corrective, Adaptive, Perfective, Preventive) | Studi kasus audit kualitas | — |
| **15** | Menerapkan keamanan dasar & etika profesi | SQL Injection (prepared statement), Hashing password (bcrypt/Argon2), Kode Etik ACM/IEEE, pentingnya dokumentasi | Diskusi & review komprehensif | — |
| **16** | **Evaluasi Akhir Semester** | **Seluruh Materi Pertemuan 1–15 (CPMK-1 s.d. CPMK-5)** | Ujian daring teracak per akun | **UAS** (100 soal) |

---

### 7. Referensi
1. Pressman, R. S., & Maxim, B. R. (2020). *Software Engineering: A Practitioner's Approach* (9th ed.). McGraw-Hill.
2. Sommerville, I. (2016). *Software Engineering* (10th ed.). Pearson.
3. Martin, R. C. (2017). *Clean Architecture: A Craftsman's Guide to Software Structure and Design*. Prentice Hall.
4. Schwaber, K., & Sutherland, J. (2020). *The Scrum Guide*.
5. ISO/IEC 25010 — *Systems and software Quality Requirements and Evaluation (SQuaRE)*.
