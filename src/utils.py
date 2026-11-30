import re
import pandas as pd
import streamlit as st

def hash_senha(senha: str) -> str:
    import hashlib
    return hashlib.sha256(senha.encode()).hexdigest()

def converter_para_float(valor):
    """Converte QUALQUER formato de moeda BR para float."""
    if valor is None or pd.isna(valor):
        return 0.0
    if isinstance(valor, (int, float)):
        return float(valor)
    
    valor_str = str(valor).strip()
    valor_str = re.sub(r'R\$\s*', '', valor_str)
    valor_str = re.sub(r'RS\s*', '', valor_str)
    valor_str = re.sub(r'R\s*', '', valor_str)
    valor_str = valor_str.strip()
    
    if '.' in valor_str and ',' in valor_str:
        valor_str = valor_str.replace('.', '').replace(',', '.')
    elif ',' in valor_str:
        partes = valor_str.split(',')
        if len(partes) == 2 and len(partes[1]) <= 2:
            valor_str = valor_str.replace(',', '.')
        else:
            valor_str = valor_str.replace(',', '')
    
    valor_str = re.sub(r'[^0-9.]', '', valor_str)
    try:
        return float(valor_str)
    except:
        return 0.0

def formatar_valor_br(valor):
    try:
        # Se já for número, formata direto
        if isinstance(valor, (int, float)):
            return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        
        # Se for texto, tenta limpar (R$, pontos, vírgulas)
        if isinstance(valor, str):
            limpo = valor.replace("R$", "").replace(".", "").replace(",", ".").strip()
            valor_float = float(limpo)
            return f"R$ {valor_float:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            
    except (ValueError, TypeError):
        pass
    
    # Se não conseguir converter de jeito nenhum, devolve o valor original ou zero
    return str(valor) if valor else "R$ 0,00"
def _parse_brl(texto: str) -> float:
    """Converte '1.234,56' ou '1234.56' ou 'R$ 1.234,56' em float."""
    if not texto:
        return 0.0
    s = str(texto).strip()
    s = re.sub(r"R\$\s*", "", s)
    s = re.sub(r"RS\s*", "", s)
    s = s.strip()
    # Remove tudo que não é dígito, vírgula ou ponto
    s = re.sub(r"[^\d,.]", "", s)

    if not s:
        return 0.0

    # Tem vírgula? Formato BR
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    else:
        # Pode ser 1234.56 ou 1.234 (só separador de milhar)
        # Se tem ponto e a parte depois tem 3 dígitos, é milhar
        if "." in s:
            partes = s.split(".")
            if len(partes[-1]) == 3 and all(len(p) == 3 for p in partes[1:]):
                s = s.replace(".", "")

    try:
        return float(s)
    except ValueError:
        return 0.0


def _formatar_brl_input(valor) -> str:
    """Formata float como '1.234,56' (sem R$)."""
    try:
        v = float(valor or 0)
        return f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except (ValueError, TypeError):
        return "0,00"


def _reformatar_campo_moeda(chave_texto):
    """Callback que reformata o valor quando o usuário sai do campo."""
    if chave_texto in st.session_state:
        valor = _parse_brl(st.session_state[chave_texto])
        st.session_state[chave_texto] = _formatar_brl_input(valor)


def campo_moeda(label, valor_inicial=0.0, key=None, help=None, placeholder="Ex: 450.000,00"):
    """
    Campo de entrada de moeda com separador de milhar BR.
    Reformata automaticamente quando o usuário sai do campo (on_change).
    Retorna o valor como float.
    """
    chave_texto = f"{key}_texto" if key else None

    # Se o campo ainda não existe, inicializa com valor formatado
    if chave_texto and chave_texto not in st.session_state:
        st.session_state[chave_texto] = _formatar_brl_input(valor_inicial)

    texto = st.text_input(
        label,
        key=chave_texto,
        help=help,
        placeholder=placeholder,
        on_change=_reformatar_campo_moeda,
        args=(chave_texto,),
    )

    return _parse_brl(texto)

def mostrar_erro_persistente(mensagem, chave="geral"):
    """
    Exibe um erro que só desaparece quando o usuário clica em OK.
    Útil para debug em produção.
    """
    import streamlit as st
    
    if f"mostrar_erro_{chave}" not in st.session_state:
        st.session_state[f"mostrar_erro_{chave}"] = True
        st.session_state[f"msg_erro_{chave}"] = mensagem

    if st.session_state[f"mostrar_erro_{chave}"]:
        with st.container():
            col1, col2 = st.columns([0.9, 0.1])
            with col1:
                st.error(f"❌ **Erro no sistema:**\n\n{st.session_state[f'msg_erro_{chave}']}")
            with col2:
                st.write("") # Alinhamento
                if st.button("OK", key=f"btn_ok_erro_{chave}", use_container_width=True):
                    st.session_state[f"mostrar_erro_{chave}"] = False
                    st.rerun()