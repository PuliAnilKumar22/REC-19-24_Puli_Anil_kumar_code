import sys
import os
import json
from rag import run_rag_query

# Reconfigure stdout for UTF-8 support on Windows terminals
sys.stdout.reconfigure(encoding='utf-8')

# Ground truth test set for verification
EVAL_DATASET = [
    {
        "query": "How do I calibrate the vacuum function on the PT-LT100?",
        "expected_answerable": True,
        "expected_steps_count": 7,
        "key_page_citations": [42, 44],
        "key_images": {}
    },
    {
        "query": "How do I run a leak test on a blister pack, step by step?",
        "expected_answerable": True,
        "expected_steps_count": 10,
        "key_page_citations": [14, 21, 22, 23],
        "key_images": {
            1: ".rag_cache/images/page_14_img_2_Image189.jpg",
            2: ".rag_cache/images/page_14_img_3_Image190.jpg"
        }
    },
    {
        "query": "How do I connect an external balance and weigh the sample before/after a test?",
        "expected_answerable": True,
        "expected_steps_count": 6,
        "key_page_citations": [16, 25, 26, 27],
        "key_images": {
            1: ".rag_cache/images/page_16_img_1_Image176.jpg"
        }
    },
    {
        "query": "How do I replace the vacuum pump filter?",
        "expected_answerable": True,
        "expected_steps_count": 4,
        "key_page_citations": [8, 11, 49],
        "key_images": {
            1: ".rag_cache/images/page_11_img_1_Image176.jpg"
        }
    },
    {
        "query": "How do I set up user access control / log in as a user?",
        "expected_answerable": True,
        "expected_steps_count": 10,
        "key_page_citations": [18, 19, 35, 36, 37],
        "key_images": {}
    },
    {
        "query": "How do I update the instrument firmware over Wi-Fi?",
        "expected_answerable": False,
        "expected_steps_count": 0,
        "key_page_citations": [],
        "key_images": {}
    }
]

def calculate_word_similarity(text1, text2):
    """
    Computes Jaccard Similarity of words between two text snippets
    """
    w1 = set(text1.lower().split())
    w2 = set(text2.lower().split())
    if not w1 and not w2:
        return 1.0
    return len(w1.intersection(w2)) / len(w1.union(w2))

def parse_page_from_citation(citation):
    """
    Helper to extract page number(s) from a citation string
    e.g. 'Page 14, Figure 13' -> [14]
    """
    words = citation.lower().split()
    pages = []
    for i, w in enumerate(words):
        w_clean = w.strip(".,!:")
        if w_clean == "page" and i + 1 < len(words):
            next_w = words[i+1].strip(".,!:")
            try:
                pages.append(int(next_w))
            except ValueError:
                pass
        elif w_clean.isdigit():
            pages.append(int(w_clean))
    return pages

def evaluate_system(api_key=None):
    print("=" * 80)
    print("RUNNING AUTOMATED EVALUATION PIPELINE")
    print("=" * 80)
    
    results = []
    
    total_questions = len(EVAL_DATASET)
    correct_answerable_classifications = 0
    
    total_steps_evaluated = 0
    correct_image_pairings = 0
    correct_citations = 0
    
    for item in EVAL_DATASET:
        query = item["query"]
        expected_ans = item["expected_answerable"]
        expected_count = item["expected_steps_count"]
        expected_pages = item["key_page_citations"]
        expected_images = item["key_images"]
        
        print(f"\nEvaluating Query: '{query}'")
        res = run_rag_query(query, api_key=api_key)
        
        ans = res.get("answerable", False)
        steps = res.get("steps", [])
        
        # 1. Answerability classification accuracy
        ans_correct = (ans == expected_ans)
        if ans_correct:
            correct_answerable_classifications += 1
            
        print(f"  Answerability Classification: {'PASS' if ans_correct else 'FAIL'} (Got {ans}, Expected {expected_ans})")
        
        if expected_ans and ans:
            # Evaluate steps
            print(f"  Steps Count: Got {len(steps)}, Expected {expected_count}")
            
            steps_pass = 0
            imgs_pass = 0
            citations_pass = 0
            
            for step in steps:
                total_steps_evaluated += 1
                s_num = step.get("step_number")
                s_text = step.get("text", "")
                s_citation = step.get("citation", "")
                s_img = step.get("image_path")
                
                # Check citation grounding
                pages_cited = parse_page_from_citation(s_citation)
                citation_valid = any(p in expected_pages for p in pages_cited) if expected_pages else True
                if citation_valid:
                    correct_citations += 1
                    citations_pass += 1
                    
                # Check image association
                expected_img = expected_images.get(s_num)
                img_valid = False
                if expected_img is None:
                    img_valid = (s_img is None)
                else:
                    # Compare filenames/relative paths
                    if s_img:
                        img_valid = (os.path.basename(s_img) == os.path.basename(expected_img))
                
                if img_valid:
                    correct_image_pairings += 1
                    imgs_pass += 1
            
            print(f"  Step Citations Accuracy: {citations_pass}/{len(steps)} steps correct")
            print(f"  Step Image Pairing Accuracy: {imgs_pass}/{len(steps)} steps correct")
            
            results.append({
                "query": query[:30] + "...",
                "ans_correct": ans_correct,
                "steps_count_diff": abs(len(steps) - expected_count),
                "citations_acc": citations_pass / len(steps) if steps else 0.0,
                "images_acc": imgs_pass / len(steps) if steps else 0.0
            })
        else:
            results.append({
                "query": query[:30] + "...",
                "ans_correct": ans_correct,
                "steps_count_diff": 0,
                "citations_acc": 1.0 if ans_correct else 0.0,
                "images_acc": 1.0 if ans_correct else 0.0
            })

    # Summary metrics calculation
    ans_accuracy = correct_answerable_classifications / total_questions
    citation_accuracy = correct_citations / total_steps_evaluated if total_steps_evaluated > 0 else 1.0
    image_accuracy = correct_image_pairings / total_steps_evaluated if total_steps_evaluated > 0 else 1.0

    print("\n" + "=" * 80)
    print("EVALUATION METRICS SUMMARY")
    print("=" * 80)
    print(f"1. Answerability Classification Accuracy: {ans_accuracy * 100:.1f}% ({correct_answerable_classifications}/{total_questions})")
    print(f"2. Grounding & Citation Accuracy:       {citation_accuracy * 100:.1f}% ({correct_citations}/{total_steps_evaluated})")
    print(f"3. Image-Step Pairing Precision:        {image_accuracy * 100:.1f}% ({correct_image_pairings}/{total_steps_evaluated})")
    print("-" * 80)
    print(f"{'Query (Truncated)':<35} | {'Ans Match':<10} | {'Step Diff':<9} | {'Citations':<10} | {'Images':<6}")
    print("-" * 80)
    for r in results:
        print(f"{r['query']:<35} | {'YES' if r['ans_correct'] else 'NO':<10} | {r['steps_count_diff']:<9} | {r['citations_acc']*100:.1f}%     | {r['images_acc']*100:.1f}%")
    print("=" * 80)

    # Save evaluation notes to a text file for submission
    eval_report = {
        "ans_accuracy": ans_accuracy,
        "citation_accuracy": citation_accuracy,
        "image_accuracy": image_accuracy,
        "details": results
    }
    with open("eval_results.json", "w") as f:
        json.dump(eval_report, f, indent=2)

if __name__ == "__main__":
    api_key = sys.argv[1] if len(sys.argv) > 1 else None
    evaluate_system(api_key)
