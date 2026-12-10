import ast
import operator
from pathlib import Path
from pypdf import PdfReader

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}

def _eval_node(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
        left = _eval_node(node.left)
        right = _eval_node(node.right)
        if isinstance(node.op, (ast.Div, ast.FloorDiv, ast.Mod)) and right == 0:
            raise ValueError("Division par zéro")
        return OPERATORS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in OPERATORS:
        return OPERATORS[type(node.op)](_eval_node(node.operand))
    raise ValueError("Expression non autorisée")

def calculator(expression: str) -> str:
    """Effectue un calcul mathématique sécurisé."""
    try:
        tree = ast.parse(expression.strip(), mode="eval")
        result = _eval_node(tree.body)
        return str(result)
    except Exception as e:
        return f"Erreur de calcul : {e}"

def read_pdf(file_path: str, max_chars: int = 8000) -> str:
    """Lit et extrait le texte d'un fichier PDF local."""
    path = Path(file_path.strip())
    if not path.exists():
        return f"Erreur : Le fichier '{file_path}' est introuvable dans le dossier AgentIA."
    if path.suffix.lower() != ".pdf":
        return "Erreur : Le fichier doit être au format .pdf."

    try:
        reader = PdfReader(str(path))
        pages_text = []
        for idx, page in enumerate(reader.pages, start=1):
            content = page.extract_text() or ""
            if content.strip():
                pages_text.append(f"--- Page {idx} ---\n{content.strip()}")

        full_text = "\n\n".join(pages_text)
        if not full_text:
            return "Le PDF ne contient pas de texte extractible (peut-être un scan image)."

        if len(full_text) > max_chars:
            return full_text[:max_chars] + "\n\n[... Texte tronqué pour respecter la limite de contexte ...]"
        return full_text
    except Exception as e:
        return f"Erreur lors de la lecture du PDF : {e}"
