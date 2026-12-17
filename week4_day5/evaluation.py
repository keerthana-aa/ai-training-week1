from task1 import find_skills

# Golden Dataset - 8 resumes

golden_data = [
    {
        "resume": "Python SQL machine learning",
        "expected": ["python", "sql", "machine learning"]
    },
    {
        "resume": "Python Java Django",
        "expected": ["python"]
    },
    {
        "resume": "Python deep learning TensorFlow",
        "expected": ["python", "deep learning", "tensorflow"]
    },
    {
        "resume": "SQL pandas numpy data analysis",
        "expected": ["sql", "pandas", "numpy", "data analysis"]
    },
    {
        "resume": "FastAPI Python Docker Git",
        "expected": ["fastapi", "python", "docker", "git"]
    },
    {
        "resume": "PyTorch NLP LLM",
        "expected": ["pytorch", "nlp", "llm"]
    },
    {
        "resume": "AWS Docker Generative AI",
        "expected": ["aws", "docker", "generative ai"]
    },
    {
        "resume": "Python SQL machine learning pandas",
        "expected": ["python", "sql", "machine learning", "pandas"]
    }
]


# Improved extraction using skill aliases
def improved_extraction(text):

    skills = set(find_skills(text))
    text = text.lower()

    aliases = {
        "ml": "machine learning",
        "dl": "deep learning",
        "gen ai": "generative ai"
    }

    for alias, skill in aliases.items():
        if alias in text:
            skills.add(skill)

    return list(skills)


# Evaluation function
def evaluate(extraction_function):

    tp = 0
    fp = 0
    fn = 0
    exact_matches = 0

    for item in golden_data:

        expected = set(item["expected"])
        predicted = set(extraction_function(item["resume"]))

        tp += len(expected & predicted)
        fp += len(predicted - expected)
        fn += len(expected - predicted)

        if expected == predicted:
            exact_matches += 1

    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0

    extraction_accuracy = (
        tp / (tp + fp + fn)
        if tp + fp + fn else 0
    )

    exact_accuracy = exact_matches / len(golden_data)

    return {
        "precision": precision,
        "recall": recall,
        "extraction_accuracy": extraction_accuracy,
        "exact_accuracy": exact_accuracy
    }


# First evaluation
before = evaluate(find_skills)

# After improvement
after = evaluate(improved_extraction)


print("\n===== BEFORE IMPROVEMENT =====")
print("Precision:", round(before["precision"], 2))
print("Recall:", round(before["recall"], 2))
print("Extraction Accuracy:", round(before["extraction_accuracy"], 2))


print("\n===== AFTER IMPROVEMENT =====")
print("Precision:", round(after["precision"], 2))
print("Recall:", round(after["recall"], 2))
print("Extraction Accuracy:", round(after["extraction_accuracy"], 2))


# Compare two runs
run1 = evaluate(improved_extraction)
run2 = evaluate(improved_extraction)

score_difference = abs(
    run1["extraction_accuracy"] -
    run2["extraction_accuracy"]
)

print("\n===== TWO RUN COMPARISON =====")
print("Run 1 Score:", round(run1["extraction_accuracy"], 2))
print("Run 2 Score:", round(run2["extraction_accuracy"], 2))
print("Average Score Difference:", round(score_difference, 2))


# Biggest weakness
print("\n===== BIGGEST WEAKNESS =====")

if after["recall"] < after["precision"]:
    print("Biggest weakness: Missing skills in resume extraction.")
elif after["precision"] < after["recall"]:
    print("Biggest weakness: Extra incorrect skills extracted.")
else:
    print("Precision and Recall are balanced.")

