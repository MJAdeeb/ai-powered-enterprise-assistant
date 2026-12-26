
import re


SECTION_KEYWORDS = {
    "Workplace violence": [
        "workplace violence",
        "violent",
        "physical assault",
        "threats",
        "threaten",
        "property damage",
        "threatens",
        "threatening",
        "someone threatens me",
    ],

    "Workplace harassment": [
        "sexual harassment",
        "workplace harassment",
        "harassment",
        "gossip",
        "unwanted advances",
        "workplace bullying",
    ],

    "Attendance": [
        "attendance",
        "absent",
        "absence",
        "coming to work",
        "working hours",
        "miss work",
        "missed work",
        "failure to report",
        "informing the company",
        "inform my manager",
        "emergency leave",
        "late to work",
        "late arrival",
    ],

    "Confidentiality and data protection": [
        "confidential",
        "confidentiality",
        "private information",
        "employee information",
        "personal information",
        "data protection",
        "sensitive data",
        "company information",
        "company data",
        "client information",
        "customer information",
        "non-disclosure",
        "nda",
        "disclose information",
        "sharing information",
        "information security",
        "data security",
    ],

    "Parental leave": [
        "parental leave",
        "returning from parental leave",
        "after parental leave",
    ],

    "Paternity and maternity leave": [
        "maternity leave",
        "paternity leave",
        "maternity",
        "paternity",
    ],
}


def identify_section(question: str):
    """
    Identify the relevant handbook section
    using keyword matching.
    """

    question = question.lower().strip()

    for section, keywords in SECTION_KEYWORDS.items():

        for keyword in keywords:

            pattern = r"\b" + re.escape(keyword) + r"\b"

            if re.search(pattern, question):
                return section

    return None


if __name__ == "__main__":

    test_questions = [
        "What is workplace harassment?",
        "How do I report sexual harassment?",
        "What happens if someone threatens me?",
        "What is the company's attendance policy?",
        "What are the rules for handling confidential company information?",
        "What is the confidentiality policy?",
        "How does the company protect employee information?",
        "What is the annual leave policy?",
        "What are the maternity leave rules?",
        "What is the paternity leave policy?",
    ]

    for question in test_questions:
        print("\nQuestion:", question)
        print("Selected section:", identify_section(question))
