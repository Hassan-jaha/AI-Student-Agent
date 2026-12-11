# 🎓 AI Student Agent

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white) ![Streamlit](https://img.shields.io/badge/Streamlit-1.38%2B-FF4B4B?logo=streamlit&logoColor=white) ![Ollama](https://img.shields.io/badge/Ollama-Llama%203.2%3A1B-black?logo=ollama&logoColor=white) ![Groq](https://img.shields.io/badge/Groq-Cloud%20Fallback-orange) ![SQLite](https://img.shields.io/badge/SQLite-Persistent%20Memory-003B57?logo=sqlite&logoColor=white)

Un assistant pédagogique intelligent conçu dans le cadre du **Master 2 Systèmes Intelligents pour l'Éducation (SIE)** à l'**École Normale Supérieure (ENS) de Meknès**.

**AI Student Agent** dépasse le cadre d'un simple chatbot conversationnel : il intègre une **architecture hybride (Local + Cloud)**, des **outils déterministes sécurisés**, une **lecture dynamique de cours au format PDF** et une **mémoire conversationnelle persistante**.

---

## ✨ Fonctionnalités Principales

* 🧠 **Moteur LLM Hybride (`agent.py`) :**
  * **Mode Local (Hors-ligne) :** Exécution rapide sur poste client via **Ollama** (`llama3.2:1b`) garantissant la confidentialité des données académiques.
  * **Mode Cloud (En ligne) :** Bascule automatique vers **Groq API** avec mécanisme de repli multi-modèles (`llama-3.3-70b-versatile`, `openai/gpt-oss-20b`, `qwen/qwen3-32b`) lors du déploiement sur Streamlit Community Cloud.
* 🧮 **Calculatrice Déterministe Sécurisée (`tools.py`) :**
  * Détection directe par expression régulière et évaluation via arbre syntaxique Python (`ast.parse`) sans recours à la fonction risquée `eval()`.
* 📄 **Analyseur de Cours & Générateur de Quiz (`tools.py`) :**
  * Extraction de texte depuis des supports de cours ou CV au format PDF (`pypdf`), mise en cache dans `st.session_state` et génération de résumés structurés ou de QCM interactifs (sans dévoiler les réponses à l'avance).
* 💾 **Mémoire Persistante (`memory.py`) :**
  * Sauvegarde chronologique des échanges dans une base relationnelle locale **SQLite** (`agent_memory.db`) permettant à l'agent de retenir le profil et le sujet de recherche de l'étudiant même après redémarrage.
* ⚡ **Interface Web Temps Réel (`app.py`) :**
  * Application interactive développée sous **Streamlit** avec affichage mot à mot (*Streaming* natif en Python), téléversement de fichiers PDF et gestion de la mémoire.

---

## 🏗️ Architecture Modulaire du Projet

```text
AI-Student-Agent/
├── app.py              # Interface utilisateur Streamlit & Streaming temps réel
├── agent.py            # Orchestrateur hybride (Ollama Local / Groq Cloud) & routage
├── tools.py            # Outils déterministes : calculatrice AST et lecteur PDF
├── memory.py           # Gestion de la persistance SQLite (agent_memory.db)
├── requirements.txt    # Dépendances Python du projet
├── .gitignore          # Exclusion de venv/, *.db et fichiers temporaires
└── README.md           # Documentation technique du projet
```

### Flux d'Exécution

```text
[Étudiant] ──▶ [Interface Streamlit (app.py)] ──▶ [Orchestrateur (agent.py)]
                                                         │
                         ┌───────────────────────────────┼───────────────────────────────┐
                         ▼                               ▼                               ▼
               [Outils (tools.py)]             [Mémoire (memory.py)]           [Moteur LLM Hybride]
               • Calculatrice (ast)            • Base SQLite locale            • Ollama (llama3.2:1b)
               • Lecteur PDF (pypdf)           • Historique persistant         • Groq API (Auto-Fallback)
```

---

## 🚀 Installation et Exécution en Local (Windows / Linux / macOS)

### 1. Prérequis : Installer Ollama et le modèle léger

Téléchargez [Ollama](https://ollama.com/), puis récupérez le modèle optimisé `llama3.2:1b` :

```bash
ollama pull llama3.2:1b
```

### 2. Cloner le dépôt et créer l'environnement virtuel

```bash
git clone https://github.com/Hassan-jaha/AI-Student-Agent.git
cd AI-Student-Agent

python -m venv venv
# Sous Windows PowerShell :
.\venv\Scripts\Activate.ps1
# Sous Linux / macOS :
source venv/bin/activate
```

### 3. Installer les dépendances Python

```bash
python -m pip install -r requirements.txt
```

### 4. Lancer l'application

```bash
python -m streamlit run app.py
```

L'interface sera accessible localement à l'adresse : **`http://localhost:8501`**.

---

## ☁️ Déploiement en Ligne (Streamlit Community Cloud)

L'application est conçue pour basculer automatiquement en mode Cloud dès qu'une clé API Groq est détectée :

1. Créer un compte gratuit sur [Groq Console](https://console.groq.com/) et générer une clé API (`gsk_...`).
2. Connecter ce dépôt GitHub à [Streamlit Community Cloud](https://share.streamlit.io/) avec `app.py` comme fichier principal.
3. Ajouter la clé dans **App Settings > Secrets** au format TOML :

   ```toml
   GROQ_API_KEY = "gsk_votre_cle_api_ici"
   ```

---

## 🧪 Scénarios de Test Validés

| Fonctionnalité | Exemple de Requête | Comportement de l'Agent |
| :--- | :--- | :--- |
| **Calcul exact** | `Calcule 125 * 48` | Routage instantané vers `calculator()` (`ast`) et restitution exacte (`6000`). |
| **Analyse de PDF** | Téléversement d'un cours PDF + *"Fais-moi un résumé"* | Extraction du texte via `pypdf` et synthèse structurée. |
| **Révision active** | *"Donne-moi un quiz sur ce cours"* | Génération d'un QCM interactif sans afficher les solutions immédiatement. |
| **Persistance** | *"Qui suis-je et quel est mon sujet ?"* | Rappel du profil étudiant enregistré dans `agent_memory.db`. |

---

## 👨‍💻 Auteur

**Hassan Jaha**\
Étudiant en Master 2 — *Systèmes Intelligents pour l'Éducation (SIE)*\
École Normale Supérieure (ENS) de Meknès — Université Moulay Ismaïl