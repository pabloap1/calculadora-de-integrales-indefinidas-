import streamlit as st
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application

# Configuración de la página
st.set_page_config(page_title="Calculadora de Integrales con Cursor", layout="wide")

st.title("🧮 Calculadora de Integrales (Modo Edición)")

# --- ESTADO DE LA SESIÓN ---
if 'tokens' not in st.session_state:
    st.session_state.tokens = []
if 'cursor' not in st.session_state:
    st.session_state.cursor = 0  # Posición del cursor

# --- FUNCIONES DE NAVEGACIÓN Y EDICIÓN ---
def add_token(token):
    # Insertar en la posición actual del cursor
    st.session_state.tokens.insert(st.session_state.cursor, token)
    st.session_state.cursor += 1

def move_left():
    if st.session_state.cursor > 0:
        st.session_state.cursor -= 1

def move_right():
    if st.session_state.cursor < len(st.session_state.tokens):
        st.session_state.cursor += 1

def delete_back():
    if st.session_state.cursor > 0:
        st.session_state.tokens.pop(st.session_state.cursor - 1)
        st.session_state.cursor -= 1

def clear_all():
    st.session_state.tokens = []
    st.session_state.cursor = 0

# --- VISUALIZACIÓN CON CURSOR ---
def get_visual_latex_with_cursor():
    # Copiamos los tokens para no alterar el original
    display_tokens = list(st.session_state.tokens)
    # Insertamos un símbolo de cursor visual (barra vertical roja)
    cursor_symbol = r"{\color{red}|}"
    display_tokens.insert(st.session_state.cursor, cursor_symbol)
    
    raw = "".join(display_tokens)
    # Reemplazos estéticos
    v = raw.replace("**", "^").replace("*", "\\cdot ")
    v = v.replace("sin(", "\\sin(").replace("cos(", "\\cos(").replace("tan(", "\\tan(")
    v = v.replace("cot(", "\\cot(").replace("ln(", "\\ln(").replace("sqrt(", "\\sqrt{")
    v = v.replace("exp(", "e^{").replace("pi", "\\pi ").replace("x", "x")
    
    return f"\\int ({v}) \\, dx"

st.markdown("### 📝 Expresión (Usa las flechas para mover el cursor red{|}):")
st.latex(get_visual_latex_with_cursor())

# --- CONTROLES DE NAVEGACIÓN ---
col_nav1, col_nav2, col_nav3, col_nav4, col_nav5 = st.columns([1, 1, 1, 1, 2])

with col_nav1:
    if st.button("⬅️ Izquierda", use_container_width=True):
        move_left()
        st.rerun()

with col_nav2:
    if st.button("➡️ Derecha", use_container_width=True):
        move_right()
        st.rerun()

with col_nav3:
    if st.button("⌫ Borrar", use_container_width=True):
        delete_back()
        st.rerun()

with col_nav4:
    if st.button("🗑️ Limpiar", use_container_width=True):
        clear_all()
        st.rerun()

with col_nav5:
    # El panel principal de símbolos
    with st.popover("➕ INSERTAR SÍMBOLO", use_container_width=True):
        c1, c2 = st.columns(2)
        with c1:
            st.write("**Funciones**")
            for f in ["sin(", "cos(", "tan(", "cot(", "ln(", "exp(", "sqrt(", "pi", "e"]:
                if st.button(f, key=f"f_{f}", use_container_width=True):
                    add_token(f)
                    st.rerun()
        with c2:
            st.write("**Operadores**")
            for o in ["x", "(", ")", "+", "-", "*", "/", "**", "0"]:
                if st.button(o, key=f"o_{o}", use_container_width=True):
                    add_token(o)
                    st.rerun()
        
        st.write("**Números**")
        n_cols = st.columns(5)
        for n in range(1, 10):
            if n_cols[(n-1)%5].button(str(n), key=f"n_{n}"):
                add_token(str(n))
                st.rerun()

st.divider()

# --- CÁLCULO DE LA INTEGRAL ---
if st.session_state.tokens:
    try:
        raw_expr = "".join(st.session_state.tokens)
        x = sp.Symbol('x')
        transform_dict = {
            "sin": sp.sin, "cos": sp.cos, "tan": sp.tan, "cot": sp.cot,
            "ln": sp.log, "exp": sp.exp, "sqrt": sp.sqrt, "e": sp.exp(1), "pi": sp.pi, "x": x
        }
        transformations = standard_transformations + (implicit_multiplication_application,)
        expr_parsed = parse_expr(raw_expr, local_dict=transform_dict, transformations=transformations)
        
        resultado = sp.integrate(expr_parsed, x)
        
        st.success("✨ Resultado:")
        st.latex(f"{sp.latex(resultado)} + C")
        
    except Exception:
        st.info("💡 La expresión está incompleta o tiene errores de paréntesis. El cursor rojo | indica dónde estás escribiendo.")
else:
    st.info("Usa el panel '+' para empezar. Puedes moverte con las flechas para corregir partes de la integral.")

# Estilo
st.markdown("""
<style>
    .stButton>button { border-radius: 8px; font-weight: bold; }
    .stSuccess { font-size: 20px; }
</style>
""", unsafe_allow_html=True)
