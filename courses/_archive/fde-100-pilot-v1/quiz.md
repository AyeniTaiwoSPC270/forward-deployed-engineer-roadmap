# FDE-100 · Quiz 1 and Exam

Questions only. Answers and marking notes: [`quiz-key.md`](quiz-key.md).
Do not open the key until you have written your answers down.

---

## Q1 · Quiz 1 (10 points · 20 minutes · closed book · week 3)

Weeks 1–3 only. One point each.

**1.** In one sentence: what does a forward deployed engineer do that a support engineer does not?

**2.** Name the two things an FDE needs that a consultant typically does not. (Both are in the phrase "engineering authority, deployed".)

**3.** The FDE loop has six steps. Name them in order.

**4.** Which course in this programme trains *discovery*, and which trains *operating* a deployment?

**5.** True or false, with one line of justification: "A job that lets you configure and demo a product but never commit code is the FDE role this programme trains for."

**6.** What is the pass mark for a course, in points out of 100?

**7.** A course is failed. What happens: is it averaged, retaken, or waived?

**8.** How many focused hours is 1 credit worth?

**9.** Your week has 12 hours. Which single block is the one that produces portfolio work, and how long is it?

**10.** Why does the programme put the terminal and git in week 4–5 instead of later?

**11.** Name two of the three surfaces an FDE works in besides the editor.

**12.** You are asked to write down the exact version of every tool you installed. Give one reason this matters beyond "documentation".

---

## E1 · Exam (10 points · 40 minutes · closed notes · week 6)

### Part A — one sentence each (3 points)

**A1.** What is the difference between an absolute path and a relative path?

**A2.** What does the `x` permission bit allow that `bash script.sh` does not need?

**A3.** Name the three places a file can be in git, and the command that moves it from the first to the second.

### Part B — trace it (3 points)

You are in `/home/you/work/courses/fde-100`. For each command, say where the file
lands or what it prints. One point each.

```bash
cd ../../..            # where are you now?
mkdir -p a/b && cd a   # what is pwd?
rm -rf ../a            # what just happened, and can it be undone?
```

### Part C — diagnose (4 points)

Your GitHub Pages URL returns **404** fifteen minutes after you pushed. You
enabled Pages, the repository is public, and the push succeeded.

1. Give the three most likely causes, in order of how common they are. (2)
2. For the most likely one, the exact command or screen that confirms it. (1)
3. One cause a beginner never checks, and why it matters on Linux but not on Windows. (1)
