# Sorting Algorithms Visualizer

**Done by Omar EL Akrae**

An interactive desktop app that lets you type in your own array of numbers and watch it get sorted step by step — with full speed control and your choice of sorting algorithm.

---

## What is this?

This is a Python + Pygame program that visualizes how sorting algorithms work. Instead of just seeing the final sorted result, you watch every comparison and swap happen in real time as animated bars on screen.

---

## How to run

**Step 1 — Install Python**
Make sure Python 3 is installed on your computer.
Download it from: https://www.python.org/downloads/

**Step 2 — Install Pygame**
Open a terminal and run:
```
pip install pygame
```

**Step 3 — Run the program**
```
python main.py
```

---

## How to use it (step by step)

### Screen 1 — Enter your array
1. Type a list of numbers into the input box.
   - Separate them with spaces or commas.
   - Example: `5 3 8 1 9 2` or `10, 4, 7, 2, 6`
2. The app shows a preview of your parsed numbers below the box.
3. Click **Next →** or press **Enter** to continue.

---

### Screen 2 — Choose a sorting algorithm
1. You will see 5 algorithm buttons, each with a short description:
   - **Bubble Sort** — Compares and swaps neighbors repeatedly. Simple but slow.
   - **Insertion Sort** — Picks each element and inserts it in the right place.
   - **Selection Sort** — Finds the smallest element and moves it to the front.
   - **Merge Sort** — Splits the array in half, sorts each half, then merges them.
   - **Quick Sort** — Picks a pivot element and partitions the array around it.
2. Click the algorithm you want to use.
3. Click **Sort it! ▶** to go to the visualizer.

---

### Screen 3 — Watch the sort
1. Press **Space** or click **▶ Start** to begin the animation.
2. Watch the bars rearrange in real time:
   - **Blue** = unsorted bar
   - **Red** = bars currently being compared
   - **Yellow** = pivot element (Quick Sort)
   - **Green** = sorted in final position
3. The top-right shows live **Comparisons** and **Swaps** counts.

#### Speed control
- Drag the **Speed slider** (bottom-right) left for faster, right for slower.
- Or use your keyboard: `]` = faster, `[` = slower.
- Speed labels: Very Fast → Fast → Medium → Slow → Very Slow

#### Other buttons
- **↺ Reset** — Restores your original array so you can run the same sort again.
- **← Back** — Go back and pick a different algorithm for the same array.
- **Change Array** — Go back to the beginning and enter a new array.

---

## Sorting algorithms explained

| Algorithm      | Best Case   | Worst Case  | How it works |
|----------------|-------------|-------------|--------------|
| Bubble Sort    | O(n)        | O(n²)       | Repeatedly swaps adjacent elements if they are in the wrong order |
| Insertion Sort | O(n)        | O(n²)       | Builds the sorted list one element at a time by inserting into the right spot |
| Selection Sort | O(n²)       | O(n²)       | Finds the minimum element and places it at the beginning each pass |
| Merge Sort     | O(n log n)  | O(n log n)  | Divides in half recursively, sorts each half, then merges |
| Quick Sort     | O(n log n)  | O(n²)       | Partitions around a pivot so smaller values go left, larger go right |

---

## Requirements

- Python 3.7+
- pygame (`pip install pygame`)
