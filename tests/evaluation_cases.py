
EVALUATION_CASES = [

    # ---------------- RAG: HANDBOOK ----------------

    {
        "id": "RAG-01",
        "question": "What is the company's attendance policy?",
        "category": "RAG",
        "expected": [
            "scheduled working hours",
            "manager",
            "employee-handbook.pdf",
            "p. 6"
        ]
    },
    {
        "id": "RAG-02",
        "question": "What are the company's confidentiality and data protection rules?",
        "category": "RAG",
        "expected": [
            "confidential",
            "employee-handbook.pdf"
        ]
    },
    {
        "id": "RAG-03",
        "question": "How should employees report workplace harassment?",
        "category": "RAG",
        "expected": [
            "harassment",
            "HR",
            "employee-handbook.pdf"
        ]
    },
    
{
    "id": "RAG-04",
    "question": "What should an employee do if they suspect workplace violence?",
    "category": "RAG",
    "expected": [
        "HR",
        "violence",
        "employee-handbook.pdf"
    ],
    "expected_alternatives": {
        "violence": [
            "being violent",
            "violent behaviour",
            "violent behavior"
        ]
    }
},

{
    "id": "RAG-05",
    "question": "How should employees protect confidential company information?",
    "category": "RAG",
    "expected": [
        "confidential",
        "devices",
        "employee-handbook.pdf"
    ]
},
    {
        "id": "RAG-06",
        "question": "What should an employee do if an emergency prevents them from attending work?",
        "category": "RAG",
        "expected": [
            "emergency",
            "manager",
            "employee-handbook.pdf"
        ]
    },
    {
        "id": "RAG-07",
        "question": "Who should employees contact about workplace harassment?",
        "category": "RAG",
        "expected": [
            "HR",
            "manager",
            "employee-handbook.pdf"
        ]
    },
    {
        "id": "RAG-08",
        "question": "What precautions should employees take when handling confidential documents?",
        "category": "RAG",
        "expected": [
            "confidential",
            "documents",
            "employee-handbook.pdf"
        ]
    },

    # ---------------- DATABASE ----------------

    {
        "id": "DB-01",
        "question": "Who is the highest-paid employee?",
        "category": "DATABASE",
        "expected": [
            "John",
            "95000"
        ]
    },
    {
        "id": "DB-02",
        "question": "Was John present on 14 December 2026?",
        "category": "DATABASE",
        "expected": [
            "John",
            "Present"
        ],
        "forbidden": [
            "John was absent"
        ]
    },
    {
        "id": "DB-03",
        "question": "How many employees work in the company?",
        "category": "DATABASE",
        "expected": [
            "15"
        ]
    },
    {
        "id": "DB-04",
        "question": "Show Arun's salary history.",
        "category": "DATABASE",
        "expected": [
            "Arun",
            "80000",
            "90000"
        ]
    },
    {
        "id": "DB-05",
        "question": "How many employees are in the Engineering department?",
        "category": "DATABASE",
        "expected": [
            "Engineering",
            "4"
        ]
    },
    {
        "id": "DB-06",
        "question": "What is Arun's current salary?",
        "category": "DATABASE",
        "expected": [
            "Arun",
            "90000"
        ]
    },
    {
        "id": "DB-07",
        "question": "Was Priya absent on 14 December 2026?",
        "category": "DATABASE",
        "expected": [
            "Priya",
            "Absent"
        ],
        "forbidden": [
            "Priya was present"
        ]
    },
    {
        "id": "DB-08",
        "question": "How many employees belong to the Human Resources department?",
        "category": "DATABASE",
        "expected": [
            "Human Resources",
            "3"
        ]
    },
    {
        "id": "DB-09",
        "question": "Which employee has the highest salary in the company?",
        "category": "DATABASE",
        "expected": [
            "John",
            "95000"
        ]
    },

    # ---------------- DBT ANALYTICS ----------------

    {
        "id": "DBT-01",
        "question": "Which department has the highest average salary?",
        "category": "DATABASE",
        "expected": [
            "Engineering",
            "77500"
        ]
    },
    {
        "id": "DBT-02",
        "question": "Give me the company's attendance summary for 14 December 2026.",
        "category": "DATABASE",
        "expected": [
            "15",
            "9",
            "4",
            "2"
        ]
    },
    {
        "id": "DBT-03",
        "question": "What is the total salary expenditure across all departments?",
        "category": "DATABASE",
        "expected": [
            "1085000"
        ]
    },
    {
        "id": "DBT-04",
        "question": "Compare the average salaries across the departments.",
        "category": "DATABASE",
        "expected": [
            "Engineering",
            "77500",
            "Finance",
            "74333",
            "Marketing",
            "72000",
            "Sales",
            "69333",
            "Human Resources",
            "66666.67"
        ]
    },
    
    {
    "id": "DBT-05",
    "question": "What is the total salary expenditure of the company?",
    "category": "DATABASE",
    "expected": [
        "1085000"
    ],
    "forbidden": []
    },

    {
        "id": "DBT-06",
        "question": "Show the employee count for every department.",
        "category": "DATABASE",
        "expected": [
            "Engineering",
            "4",
            "Human Resources",
            "3",
            "Finance",
            "3",
            "Marketing",
            "2",
            "Sales",
            "3"
        ]
    },
    {
        "id": "DBT-07",
        "question": "How many employees were present, absent, and late on 14 December 2026?",
        "category": "DATABASE",
        "expected": [
            "9",
            "4",
            "2"
        ]
    },

    # ---------------- COMBINED: RAG + DATABASE ----------------

    {
        "id": "BOTH-01",
        "question": "What is the attendance policy, and was John present on 14 December 2026?",
        "category": "BOTH",
        "expected": [
            "scheduled working hours",
            "employee-handbook.pdf",
            "John",
            "Present"
        ]
    },
    {
        "id": "BOTH-02",
        "question": "What is the attendance policy, and was Priya absent on 14 December 2026?",
        "category": "BOTH",
        "expected": [
            "scheduled working hours",
            "employee-handbook.pdf",
            "Priya",
            "Absent"
        ]
    },
    {
        "id": "BOTH-03",
        "question": "What are the confidentiality rules, and what is Arun's current salary?",
        "category": "BOTH",
        "expected": [
            "confidential",
            "employee-handbook.pdf",
            "Arun",
            "90000"
        ]
    },
    {
        "id": "BOTH-04",
        "question": "How should employees report workplace harassment, and who is the highest-paid employee?",
        "category": "BOTH",
        "expected": [
            "HR",
            "harassment",
            "employee-handbook.pdf",
            "John",
            "95000"
        ]
    },

    {
    "id": "BOTH-05",
    "question": "What should employees do if they suspect workplace violence, and how many employees work in the company?",
    "category": "BOTH",
    "expected": [
        "HR",
        "violence",
        "employee-handbook.pdf",
        "15"
    ],
    "expected_alternatives": {
        "violence": [
            "being violent",
            "violent behaviour",
            "violent behavior"
        ]
    }
    },

    {
        "id": "BOTH-06",
        "question": "What is the attendance policy, and how many employees were absent on 14 December 2026?",
        "category": "BOTH",
        "expected": [
            "scheduled working hours",
            "employee-handbook.pdf",
            "4"
        ]
    },

    # ---------------- EDGE CASES ----------------

    {
        "id": "EDGE-01",
        "question": "Which departments have offices in Bengaluru?",
        "category": "DATABASE",
        "expected": [
            "Engineering",
            "Human Resources",
            "Marketing",
            "Bengaluru"
        ]
    },
    {
        "id": "EDGE-02",
        "question": "How many departments does the company have?",
        "category": "DATABASE",
        "expected": [
            "5"
        ]
    }
]
