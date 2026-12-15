import json
import html
from collections import defaultdict

import streamlit as st
import streamlit.components.v1 as components
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator

st.set_page_config(page_title="QUBIT", page_icon="Q", layout="wide")
SUPPORTED_GATES = {"X", "Y", "Z", "H"}

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=Inter:wght@400;500;600;700;800&display=swap');
:root{
  --bg:#0a1422; --panel:#0d1a2b; --panel2:#0b1626; --line:#1c2b40;
  --text:#e4e9f2; --muted:#8190a8;
  --accent:#8b7bff; --accent-dark:#2b2466;
  --cyan:#38c6e8; --violet:#7a1cf0; --magenta:#e11bf0; --teal:#0f7f96;
}
html,body,[class*="css"]{font-family:Inter,sans-serif}
.stApp{background:linear-gradient(180deg,#1b1544 0px,#0f1530 180px,var(--bg) 420px);color:var(--text)}
header[data-testid="stHeader"]{background:transparent;height:0}
[data-testid="stToolbar"]{display:none}
#MainMenu,footer{visibility:hidden}
.block-container{max-width:1900px;padding:0 1.2rem 2rem}
h1,h2,h3{color:var(--text)!important}
p,label,li{color:var(--text)}
hr{border-color:var(--line)}
code,pre{font-family:'IBM Plex Mono',monospace!important}

/* top bar */
.topbar{display:flex;align-items:center;justify-content:space-between;height:66px;
  border-bottom:1px solid var(--line);margin:0 -1.2rem 18px;padding:0 24px;background:rgba(10,20,34,.9)}
.brand{display:flex;align-items:center;gap:12px}
.brand-mark{width:34px;height:34px;border:1px solid var(--cyan);border-radius:6px;display:flex;align-items:center;
  justify-content:center;color:var(--cyan);font-weight:800;font-size:18px;background:#0b2030}
.brand-name{font-size:20px;font-weight:700;letter-spacing:.5px}
.crumbs{font-size:15px;font-weight:500}
.crumbs span{color:var(--accent)}
.pill{border:1px solid #2b3a52;border-radius:8px;padding:9px 18px;font-size:13px;font-weight:600;color:var(--text)}
.pill.on{background:var(--accent);border-color:var(--accent);color:#fff}

/* panels */
.panel{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:18px 20px}
.panel-title{font-size:16px;font-weight:700;margin-bottom:14px}
.section-label{font-size:11px;letter-spacing:1px;text-transform:uppercase;color:var(--muted);margin:4px 0 10px}
.group-label{font-size:10.5px;letter-spacing:.8px;text-transform:uppercase;color:var(--muted);
  border-top:1px solid var(--line);padding-top:14px;margin:16px 0 12px}
.gates{display:grid;grid-template-columns:repeat(6,1fr);gap:10px}
.g{height:46px;border-radius:9px;border:2px solid;display:flex;align-items:center;justify-content:center;
  font-weight:800;font-size:15px;background:transparent}
.g.base{color:var(--cyan);border-color:var(--cyan)}
.g.param{color:var(--violet);border-color:var(--violet)}
.g.aux{color:var(--magenta);border-color:var(--magenta);font-size:12px}
.g.comp{color:var(--teal);border-color:var(--teal);font-size:12px}
.g.off{opacity:.28}
.palette-note{font-size:11.5px;color:var(--muted);margin-top:16px;line-height:1.5}

/* streamlit widgets */
[data-testid="stFileUploader"]{border:1px solid var(--line);border-radius:8px;background:var(--panel2);padding:10px}
[data-testid="stFileUploaderDropzone"]{background:var(--panel2);border:1px dashed #33476a;border-radius:8px}
.stButton>button,.stDownloadButton>button{background:var(--accent);border:1px solid var(--accent);color:#fff;
  border-radius:8px;min-height:40px;font-weight:600;padding:0 22px;transition:filter .15s}
.stButton>button:hover,.stDownloadButton>button:hover{filter:brightness(1.12);border-color:#a89cff;color:#fff}
[data-testid="stMetric"]{background:var(--panel2);border:1px solid var(--line);border-radius:8px;padding:12px 16px}
[data-testid="stMetricLabel"]{color:var(--muted);font-size:12px}
[data-testid="stMetricValue"]{color:var(--text);font-size:26px;font-weight:600}
[data-testid="stTabs"] [role="tablist"]{gap:6px;border-bottom:1px solid var(--line)}
[data-testid="stTabs"] button{color:var(--text);font-size:13px;background:var(--panel2);border:1px solid var(--line);
  border-bottom:none;border-radius:8px 8px 0 0;padding:8px 18px}
[data-testid="stTabs"] button[aria-selected="true"]{color:var(--accent);background:var(--panel)}
[data-testid="stTabs"] [data-baseweb="tab-highlight"]{background:var(--accent)}
[data-testid="stTabs"] [data-baseweb="tab-border"]{background:transparent}
.file-info{font-size:12.5px;color:var(--muted);padding:10px 0}
.file-info b{color:var(--text);font-weight:500}
.status-line{border-top:1px solid var(--line);margin-top:24px;padding-top:12px;font-size:11px;color:var(--muted);
  display:flex;justify-content:space-between}
.empty{border:1px dashed #33476a;border-radius:8px;padding:28px;color:var(--muted);font-size:13px;margin-top:14px}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="topbar">
  <div class="brand"><div class="brand-mark">Q</div><div class="brand-name">QUBIT</div></div>
  <div class="crumbs">Главная страница &nbsp;/&nbsp; <span>Оптимизатор квантовых схем</span></div>
  <div style="display:flex;gap:10px"><div class="pill">Обратная связь</div><div class="pill on">MIREA · Circuit Analysis</div></div>
</div>
""", unsafe_allow_html=True)


# ---------- логика ----------
def validate_json(data):
    if not isinstance(data, dict):
        raise ValueError("Корень JSON должен быть объектом.")
    if "qubit" not in data or "column" not in data:
        raise ValueError("Не найдены поля qubit или column.")
    if not isinstance(data.get("data"), list):
        raise ValueError("Поле data должно содержать список гейтов.")
    try:
        n_qubits, n_columns = int(data["qubit"]), int(data["column"])
    except (ValueError, TypeError):
        raise ValueError("Количество кубитов и столбцов должно быть числом.")
    if n_qubits < 1 or n_columns < 0:
        raise ValueError("Некорректное количество кубитов или столбцов.")
    occupied = set()
    for i, gate in enumerate(data["data"]):
        if not isinstance(gate, dict):
            raise ValueError(f"Гейт №{i+1} имеет неправильный формат.")
        if not {"title", "type", "qubit", "column"}.issubset(gate):
            raise ValueError(f"У гейта №{i+1} отсутствуют обязательные поля.")
        name = str(gate["title"]).upper()
        if name not in SUPPORTED_GATES:
            raise ValueError(f"Гейт {name} пока не поддерживается. Доступны X, Y, Z и H.")
        try:
            q, col = int(gate["qubit"]), int(gate["column"])
        except (ValueError, TypeError):
            raise ValueError(f"Некорректные координаты гейта №{i+1}.")
        if not 0 <= q < n_qubits or col < 0:
            raise ValueError(f"Некорректные координаты гейта №{i+1}.")
        if (q, col) in occupied:
            raise ValueError(f"Несколько гейтов находятся на кубите {q} в столбце {col}.")
        occupied.add((q, col))
    return n_qubits, n_columns


def ordered_gates(data):
    return sorted(enumerate(data), key=lambda item: (int(item[1]["column"]), item[0]))


def optimize_circuit(data):
    stacks, removed, changes = defaultdict(list), set(), []
    for index, gate in ordered_gates(data):
        name, q = str(gate["title"]).upper(), int(gate["qubit"])
        stack = stacks[q]
        if stack and str(data[stack[-1]["index"]]["title"]).upper() == name:
            previous = stack.pop()
            removed.update((previous["index"], index))
            changes.append({"gate": name, "qubit": q,
                            "first_column": previous["column"],
                            "second_column": int(gate["column"])})
        else:
            stack.append({"index": index, "column": int(gate["column"])})
    return [g for i, g in enumerate(data) if i not in removed], changes


def build_circuit(data, n_qubits):
    circuit = QuantumCircuit(n_qubits)
    for _, gate in ordered_gates(data):
        name, q = str(gate["title"]).upper(), int(gate["qubit"])
        if name not in SUPPORTED_GATES:
            raise ValueError(f"Неподдерживаемый гейт: {name}")
        getattr(circuit, name.lower())(q)
    return circuit


def check_equivalent(data_before, data_after, n_qubits):
    """Проверка эквивалентности по каждому кубиту отдельно (матрицы 2x2).

    Все гейты однокубитные, поэтому схемы эквивалентны тогда и только тогда,
    когда эквивалентны цепочки гейтов на каждом кубите. Полная матрица
    2^n x 2^n не строится.
    """
    for q in range(n_qubits):
        c1, c2 = QuantumCircuit(1), QuantumCircuit(1)
        for _, g in ordered_gates(data_before):
            if int(g["qubit"]) == q:
                getattr(c1, str(g["title"]).lower())(0)
        for _, g in ordered_gates(data_after):
            if int(g["qubit"]) == q:
                getattr(c2, str(g["title"]).lower())(0)
        if not Operator(c1).equiv(Operator(c2)):
            return False
    return True


# ---------- отрисовка ----------
COL_W, ROW_H, LABEL_W, HEAD_H = 74, 64, 74, 32


def draw_circuit(data, n_qubits, n_columns, title):
    max_col = max((int(g["column"]) for g in data), default=-1)
    cols = max(n_columns, max_col + 1, 1)
    width = LABEL_W + cols * COL_W + 10
    height = HEAD_H + n_qubits * ROW_H + 14
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">']
    s.append(f'<line x1="0" y1="{HEAD_H}" x2="{width}" y2="{HEAD_H}" stroke="#1c2b40"/>')
    s.append(f'<line x1="{LABEL_W}" y1="0" x2="{LABEL_W}" y2="{height}" stroke="#1c2b40"/>')
    for col in range(cols):
        x = LABEL_W + col * COL_W + COL_W / 2
        s.append(f'<text x="{x}" y="21" text-anchor="middle" fill="#cfd8e3" font-size="12" font-family="Inter,sans-serif">{col+1}</text>')
    for q in range(n_qubits):
        y = HEAD_H + q * ROW_H + ROW_H / 2
        s.append(f'<text x="14" y="{y+4}" font-size="12" font-family="IBM Plex Mono,monospace">'
                 f'<tspan fill="#7c8cff">{q}</tspan><tspan fill="#cfd8e3"> | 0⟩</tspan></text>')
        s.append(f'<line x1="{LABEL_W+8}" y1="{y}" x2="{width-8}" y2="{y}" stroke="#59636f" stroke-width="3" stroke-linecap="round"/>')
    for gate in data:
        q, col, name = int(gate["qubit"]), int(gate["column"]), str(gate["title"]).upper()
        x = LABEL_W + col * COL_W + COL_W / 2
        y = HEAD_H + q * ROW_H + ROW_H / 2
        s.append(f'<rect x="{x-19}" y="{y-19}" width="38" height="38" rx="8" fill="#0d1a2b" stroke="#38c6e8" stroke-width="2"/>')
        s.append(f'<text x="{x}" y="{y+6}" text-anchor="middle" fill="#38c6e8" font-size="17" font-weight="800" font-family="Inter,sans-serif">{html.escape(name)}</text>')
    s.append("</svg>")
    return ('<div style="background:#0a1422;border:1px solid #1c2b40;border-radius:8px;overflow-x:auto;'
            'font-family:Inter,sans-serif">'
            f'<div style="color:#8190a8;font-size:11px;letter-spacing:1px;padding:10px 14px;border-bottom:1px solid #1c2b40">{html.escape(title)}</div>'
            f'{"".join(s)}</div>')


def circuit_height(n_qubits):
    return HEAD_H + n_qubits * ROW_H + 80


def palette_html():
    def block(label, kind, items):
        cells = "".join(
            f'<div class="g {kind}{"" if t in SUPPORTED_GATES else " off"}" title="{"" if t in SUPPORTED_GATES else "Пока не поддерживается"}">{html.escape(t)}</div>'
            for t in items)
        return f'<div class="group-label">{label}</div><div class="gates">{cells}</div>'
    return (
        '<div class="panel"><div class="panel-title">Панель гейтов</div>'
        + block("Базовые гейты", "base", ["H", "X", "Y", "Z", "√X", "√Y", "S", "S†", "T", "T†", "I"])
        + block("Параметрические гейты", "param", ["RX", "RY", "RZ", "U1", "U2", "U3"])
        + block("Вспомогательные операции", "aux", ["●", "M", "|ψ⟩", "Swap", "···"])
        + block("Составные гейты", "comp", ["QFT", "QFT†"])
        + '<div class="palette-note">Оптимизатор работает с гейтами X, Y, Z и H. '
          'Остальные показаны для справки и пока не поддерживаются.</div></div>'
    )


# ---------- раскладка ----------
left, right = st.columns([1, 3.3], gap="medium")

with left:
    st.markdown(palette_html(), unsafe_allow_html=True)

with right:
    st.markdown('<div class="section-label">01 / Исходный файл</div>', unsafe_allow_html=True)
    uploaded = st.file_uploader("Загрузить схему из QuantumMIREA (JSON)", type=["json"])

    if uploaded is None:
        st.markdown('<div class="empty">Ожидание файла. Загрузите JSON-схему, чтобы начать анализ.</div>', unsafe_allow_html=True)
        st.markdown('<div class="status-line"><span>QUBIT · Ready</span><span>Supported gates: X / Y / Z / H</span></div>', unsafe_allow_html=True)
        st.stop()

    try:
        original = json.loads(uploaded.getvalue().decode("utf-8-sig"))
        n_qubits, n_columns = validate_json(original)
    except Exception as error:
        st.error(f"Ошибка загрузки: {error}")
        st.stop()

    st.markdown(
        f'<div class="file-info">Файл: <b>{html.escape(uploaded.name)}</b> &nbsp;|&nbsp; Кубитов: <b>{n_qubits}</b>'
        f' &nbsp;|&nbsp; Столбцов: <b>{n_columns}</b> &nbsp;|&nbsp; Гейтов: <b>{len(original["data"])}</b></div>',
        unsafe_allow_html=True)

    # Сбрасываем старый результат при загрузке другого файла.
    file_key = uploaded.name + str(hash(uploaded.getvalue()))
    if st.session_state.get("file_key") != file_key:
        st.session_state.pop("qubit_result", None)
        st.session_state["file_key"] = file_key

    st.markdown('<div class="section-label">02 / Обработка</div>', unsafe_allow_html=True)
    if st.button("Запустить оптимизацию", type="primary"):
        try:
            before = build_circuit(original["data"], n_qubits)
            optimized_gates, changes = optimize_circuit(original["data"])
            after = build_circuit(optimized_gates, n_qubits)
            equivalent = check_equivalent(original["data"], optimized_gates, n_qubits)
            result_data = dict(original)
            result_data["data"] = optimized_gates
            st.session_state["qubit_result"] = {
                "result": result_data, "transformations": changes,
                "equivalent": equivalent, "original_count": before.size(),
                "optimized_count": after.size(), "original_depth": before.depth(),
                "optimized_depth": after.depth()
            }
        except Exception as error:
            st.error(f"Ошибка оптимизации: {error}")

    result = st.session_state.get("qubit_result")

    tab_scheme, tab_changes, tab_json = st.tabs(["Панель квантовых схем", "Преобразования", "JSON"])

    with tab_scheme:
        components.html(draw_circuit(original["data"], n_qubits, n_columns, "ИСХОДНАЯ СХЕМА"),
                        height=circuit_height(n_qubits), scrolling=True)
        if result is not None:
            components.html(draw_circuit(result["result"]["data"], n_qubits, n_columns, "ОПТИМИЗИРОВАННАЯ СХЕМА"),
                            height=circuit_height(n_qubits), scrolling=True)
        st.caption("Столбцы нумеруются с 1, как в редакторе QuantumMIREA.")

    if result is None:
        with tab_changes:
            st.write("Запустите оптимизацию, чтобы увидеть преобразования.")
        with tab_json:
            st.write("Запустите оптимизацию, чтобы получить JSON.")
    else:
        with tab_scheme:
            st.markdown('<div class="section-label">03 / Результаты анализа</div>', unsafe_allow_html=True)
            if result["equivalent"]:
                st.success("Проверка пройдена. Схемы эквивалентны с точностью до глобальной фазы.")
            else:
                st.error("Проверка не пройдена. Результаты оптимизации нельзя считать корректными.")
            cb, ca = result["original_count"], result["optimized_count"]
            db, da = result["original_depth"], result["optimized_depth"]
            cr = (cb - ca) / cb * 100 if cb else 0
            dr = (db - da) / db * 100 if db else 0
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Гейты", ca, delta=f"{ca-cb}")
            c2.metric("Глубина", da, delta=f"{da-db}")
            c3.metric("Сокращение гейтов", f"{cr:.1f}%")
            c4.metric("Сокращение глубины", f"{dr:.1f}%")

        with tab_changes:
            changes = result["transformations"]
            if changes:
                st.write(f"Найдено и удалено пар гейтов: {len(changes)}")
                for i, item in enumerate(changes, 1):
                    st.markdown(f'**{i}. {item["gate"]} · кубит {item["qubit"]}**\n\n'
                                f'Столбцы {item["first_column"]+1} и {item["second_column"]+1}.')
                    st.divider()
            else:
                st.write("Подходящих пар для удаления не найдено.")

        with tab_json:
            result_json = json.dumps(result["result"], ensure_ascii=False, indent=2)
            st.code(result_json, language="json")
            st.download_button("Скачать оптимизированный JSON", data=result_json.encode("utf-8"),
                               file_name="optimized_circuit.json", mime="application/json")

        st.markdown('<div class="status-line"><span>QUBIT · Analysis complete</span><span>Equivalence check: Qiskit</span></div>', unsafe_allow_html=True)
