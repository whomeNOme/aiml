# AIML Lab Code

Small, code-only repository for the eight machine-learning lab questions.

- **Live study website:** https://ml-lab-exam-prep-tau.vercel.app/
- **Full repository** (website, HTML, PDFs, plots, datasets): https://github.com/whomeNOme/aiml-lab-exam-prep

## What is in this repository

| Lab | Topic | Short commented code | Longer annotated version |
|---|---|---|---|
| 1 | Gradient Descent on Simple Functions | `lab-exam/site/lab-1.py` and `lab-1.ipynb` | — |
| 2 | Multiple Linear Regression using Gradient Descent | `lab-exam/site/lab-2.py` and `lab-2.ipynb` | — |
| 3 | Polynomial Regression | `lab-exam/site/lab-3.py` and `lab-3.ipynb` | `learn/polynomial_regression_gd_clean.org` |
| 4 | Logistic Regression using Gradient Descent | `lab-exam/site/lab-4.py` and `lab-4.ipynb` | — |
| 5 | Simple Naïve Bayes Classification | `lab-exam/site/lab-5.py` and `lab-5.ipynb` | `learn/naive_bayes.org` |
| 6 | Gaussian Naïve Bayes Classification | `lab-exam/site/lab-6.py` and `lab-6.ipynb` | `learn/gaussian_naive_bayes_classification/` |
| 7 | Multinomial Naïve Bayes for Text Classification | `lab-exam/site/lab-7.py` and `lab-7.ipynb` | `learn/multinomial_naive_bayes_text_classification/` |
| 8 | Glass Type Classification Using KNN | `lab-exam/site/lab-8.py` and `lab-8.ipynb` | `learn/glass_knn_classification/` |

Also included:

- `lab-exam/lessons/1.txt` … `8.txt`: lesson sources.
- `lab-exam/build.py`: rebuilds the full website and notebooks.
- `lab-exam/site/glass.data`: dataset for Lab 8.
- `learn/dbscan_clustering/`: extra longer example.
- `lab'/Programs/`: separate OOP lab code.

## Download on a Windows lab PC

### Command Prompt (CMD)

```bat
curl.exe -L https://github.com/whomeNOme/aiml/archive/refs/heads/main.zip -o aiml.zip
tar -xf aiml.zip
cd aiml-main
```

### PowerShell

```powershell
curl.exe -L https://github.com/whomeNOme/aiml/archive/refs/heads/main.zip -o aiml.zip
tar -xf aiml.zip
cd aiml-main
```

> Type `curl.exe`, not `curl`: in Windows PowerShell, plain `curl` is an alias for `Invoke-WebRequest`. The `-L` flag is required because GitHub redirects the download.

### Older Windows PowerShell backup

If `curl.exe` or `tar` is unavailable:

```powershell
iwr "https://github.com/whomeNOme/aiml/archive/refs/heads/main.zip" -OutFile "aiml.zip"
Expand-Archive aiml.zip -DestinationPath .
cd aiml-main
```

### Download one file only

CMD:

```bat
curl.exe -L https://raw.githubusercontent.com/whomeNOme/aiml/main/lab-exam/site/lab-1.py -o lab-1.py
```

PowerShell:

```powershell
iwr "https://raw.githubusercontent.com/whomeNOme/aiml/main/lab-exam/site/lab-1.py" -OutFile "lab-1.py"
```

## Run the code

```powershell
python -m pip install numpy pandas matplotlib scikit-learn jupyter
cd aiml-main\lab-exam\site
python lab-1.py
```

For Lab 8, stay inside `lab-exam\site` because the script reads `glass.data` from the current folder:

```powershell
cd aiml-main\lab-exam\site
python lab-8.py
```

To open the notebooks interactively:

```powershell
cd aiml-main\lab-exam\site
jupyter notebook
```
