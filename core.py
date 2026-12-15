import os
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import networkx as nx
import sqlite3
import json
import math
from datetime import date
from io import BytesIO

APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(APP_DIR, "data_proyek.db")

DEFAULT_ACTIVITIES = [
    ["A", "Penentuan dan survei lahan", "", 1, 1, 1, 2],
    ["B", "Pembersihan lahan", "A", 2, 1, 2, 3],
    ["C", "Pengolahan tanah", "B", 2, 1, 2, 3],
    ["D", "Pembuatan bedengan", "C", 1, 1, 1, 2],
    ["E", "Pengadaan benih dan sarana", "A", 2, 1, 2, 3],
    ["F", "Pemilihan dan pemeriksaan benih", "E", 1, 1, 1, 2],
    ["G", "Pemberian pupuk dasar", "D", 1, 1, 1, 2],
    ["H", "Penanaman benih", "F,G", 1, 1, 1, 2],
    ["I", "Perkecambahan dan perawatan awal", "H", 5, 3, 5, 7],
    ["J", "Penyulaman tanaman", "I", 1, 1, 1, 2],
    ["K", "Pemasangan ajir/lanjaran", "J", 2, 1, 2, 3],
    ["L", "Pemeliharaan dan penyiraman rutin", "K", 25, 20, 25, 30],
    ["M", "Pemupukan susulan", "K", 1, 1, 1, 3],
    ["N", "Pemantauan dan pengendalian hama/penyakit", "K", 2, 1, 2, 4],
    ["O", "Pemanenan kacang panjang", "L,M,N", 3, 2, 3, 5],
]
COLUMNS = ["Kode", "Aktivitas", "Predecessor", "Durasi CPM", "a", "m", "b"]

def db_connect():
    return sqlite3.connect(DB_PATH)

def init_db():
    with db_connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                project_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT,
                start_date TEXT NOT NULL,
                target_date TEXT,
                unit TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS activities (
                project_id TEXT PRIMARY KEY,
                payload TEXT NOT NULL,
                FOREIGN KEY(project_id) REFERENCES projects(project_id)
            )
        """)

def save_project(project):
    with db_connect() as conn:
        conn.execute("""
            INSERT INTO projects(project_id,name,description,start_date,target_date,unit)
            VALUES(?,?,?,?,?,?)
            ON CONFLICT(project_id) DO UPDATE SET
                name=excluded.name,
                description=excluded.description,
                start_date=excluded.start_date,
                target_date=excluded.target_date,
                unit=excluded.unit
        """, (
            project["project_id"], project["name"], project["description"],
            str(project["start_date"]), str(project["target_date"]) if project["target_date"] else "",
            project["unit"]
        ))

def save_activities(project_id, df):
    payload = df[COLUMNS].to_json(orient="records")
    with db_connect() as conn:
        conn.execute("""
            INSERT INTO activities(project_id,payload) VALUES(?,?)
            ON CONFLICT(project_id) DO UPDATE SET payload=excluded.payload
        """, (project_id, payload))

def load_project(project_id):
    with db_connect() as conn:
        row = conn.execute(
            "SELECT project_id,name,description,start_date,target_date,unit FROM projects WHERE project_id=?",
            (project_id,)
        ).fetchone()
    if not row:
        return None
    return {
        "project_id": row[0], "name": row[1], "description": row[2],
        "start_date": date.fromisoformat(row[3]),
        "target_date": date.fromisoformat(row[4]) if row[4] else None,
        "unit": row[5]
    }

def load_activities(project_id):
    with db_connect() as conn:
        row = conn.execute("SELECT payload FROM activities WHERE project_id=?", (project_id,)).fetchone()
    if not row:
        return pd.DataFrame(DEFAULT_ACTIVITIES, columns=COLUMNS)
    records = json.loads(row[0])
    return pd.DataFrame(records, columns=COLUMNS)

def list_projects():
    with db_connect() as conn:
        rows = conn.execute("SELECT project_id,name FROM projects ORDER BY name").fetchall()
    return rows

def parse_predecessors(value):
    return [x.strip() for x in str(value).split(",") if x.strip()]

def validate_and_calculate(data):
    df = data.copy().fillna("")
    for col in ["Kode", "Aktivitas", "Predecessor"]:
        df[col] = df[col].astype(str).str.strip()

    if df.empty:
        raise ValueError("Minimal harus ada satu aktivitas.")
    if (df["Kode"] == "").any():
        raise ValueError("Kode aktivitas tidak boleh kosong.")
    if df["Kode"].duplicated().any():
        raise ValueError("Kode aktivitas harus unik dan tidak boleh duplikat.")
    if (df["Aktivitas"] == "").any():
        raise ValueError("Nama aktivitas tidak boleh kosong.")

    ids = set(df["Kode"])
    graph = nx.DiGraph()
    graph.add_nodes_from(df["Kode"])
    rows = {r["Kode"]: r for _, r in df.iterrows()}

    for _, row in df.iterrows():
        preds = parse_predecessors(row["Predecessor"])
        if len(preds) != len(set(preds)):
            raise ValueError(f"Predecessor aktivitas {row['Kode']} tidak boleh berulang.")
        if row["Kode"] in preds:
            raise ValueError(f"Aktivitas {row['Kode']} tidak boleh menjadi predecessor dirinya sendiri.")
        for pred in preds:
            if pred not in ids:
                raise ValueError(f"Predecessor {pred} pada aktivitas {row['Kode']} tidak ditemukan.")
            graph.add_edge(pred, row["Kode"])

    if not nx.is_directed_acyclic_graph(graph):
        raise ValueError("Hubungan predecessor membentuk siklus. Periksa kembali datanya.")

    numeric = {}
    for _, row in df.iterrows():
        code = row["Kode"]
        try:
            d, a, m, b = [float(row[c]) for c in ["Durasi CPM", "a", "m", "b"]]
        except (TypeError, ValueError):
            raise ValueError(f"Durasi dan estimasi aktivitas {code} harus berupa angka.")
        if min(d, a, m, b) <= 0:
            raise ValueError(f"Durasi dan estimasi aktivitas {code} harus lebih dari 0.")
        if not (a <= m <= b):
            raise ValueError(f"Estimasi aktivitas {code} harus memenuhi a ≤ m ≤ b.")
        numeric[code] = {"d": d, "a": a, "m": m, "b": b}

    order = list(nx.topological_sort(graph))
    result_rows = []

    def schedule(duration_map):
        es, ef, ls, lf = {}, {}, {}, {}
        for node in order:
            es[node] = max([ef[p] for p in graph.predecessors(node)] or [0.0])
            ef[node] = es[node] + duration_map[node]
        total = max(ef.values()) if ef else 0.0
        for node in reversed(order):
            lf[node] = min([ls[s] for s in graph.successors(node)] or [total])
            ls[node] = lf[node] - duration_map[node]
        return es, ef, ls, lf, total

    cpm_durations = {k: v["d"] for k, v in numeric.items()}
    es, ef, ls, lf, cpm_total = schedule(cpm_durations)

    for node in order:
        info = numeric[node]
        te = (info["a"] + 4 * info["m"] + info["b"]) / 6
        variance = ((info["b"] - info["a"]) / 6) ** 2
        slack = ls[node] - es[node]
        result_rows.append({
            "Kode": node, "Aktivitas": rows[node]["Aktivitas"],
            "Predecessor": rows[node]["Predecessor"],
            "Durasi": cpm_durations[node], "ES": es[node], "EF": ef[node],
            "LS": ls[node], "LF": lf[node], "Slack": slack,
            "Kritis": "Ya" if abs(slack) < 1e-8 else "Tidak",
            "a": info["a"], "m": info["m"], "b": info["b"],
            "TE": te, "Varians": variance, "SD Aktivitas": math.sqrt(variance)
        })
    cpm_result = pd.DataFrame(result_rows)

    te_durations = {row["Kode"]: row["TE"] for row in result_rows}
    pes, pef, pls, plf, pert_total = schedule(te_durations)
    pert_slack = {n: pls[n] - pes[n] for n in order}
    pert_critical_nodes = {n for n in order if abs(pert_slack[n]) < 1e-8}

    # Enumerate every source-to-sink path and retain paths whose length equals project duration.
    sources = [n for n in order if graph.in_degree(n) == 0]
    sinks = [n for n in order if graph.out_degree(n) == 0]
    all_paths = []
    for source in sources:
        for sink in sinks:
            all_paths.extend(list(nx.all_simple_paths(graph, source, sink)))

    def path_length(path, durations):
        return sum(durations[n] for n in path)

    cpm_paths = []
    for path in all_paths:
        length = path_length(path, cpm_durations)
        if abs(length - cpm_total) < 1e-7:
            cpm_paths.append({"Jalur": " → ".join(path), "Aktivitas": path, "Durasi": length})

    pert_paths = []
    for path in all_paths:
        length = path_length(path, te_durations)
        if abs(length - pert_total) < 1e-7:
            pert_paths.append({"Jalur": " → ".join(path), "Aktivitas": path, "Durasi": length})

    # If multiple expected-time critical paths exist, show each variance.
    for item in pert_paths:
        item["Varians Jalur"] = sum(numeric[n]["a"] * 0 + ((numeric[n]["b"] - numeric[n]["a"]) / 6) ** 2 for n in item["Aktivitas"])
        item["SD Jalur"] = math.sqrt(item["Varians Jalur"])

    # For the single project probability display, use the largest variance among tied longest PERT paths.
    project_variance = max([p["Varians Jalur"] for p in pert_paths], default=0.0)
    project_sd = math.sqrt(project_variance)

    return {
        "graph": graph, "order": order, "cpm": cpm_result,
        "cpm_total": cpm_total, "cpm_paths": cpm_paths,
        "pert_total": pert_total, "pert_paths": pert_paths,
        "pert_variance": project_variance, "pert_sd": project_sd,
        "pert_es": pes, "pert_ef": pef, "pert_ls": pls, "pert_lf": plf,
        "pert_slack": pert_slack, "pert_critical_nodes": pert_critical_nodes
    }

def normal_probability(target, mean, sd):
    if sd <= 0:
        probability = 1.0 if target >= mean else 0.0
        z = math.inf if target >= mean else -math.inf
        return z, probability
    z = (target - mean) / sd
    probability = 0.5 * (1 + math.erf(z / math.sqrt(2)))
    return z, probability

def gantt_figure(result_df, title="Gantt Chart"):
    chart = result_df.copy()
    chart["Mulai"] = chart["ES"]
    chart["Selesai"] = chart["EF"]
    chart["Status"] = chart["Kritis"].map({"Ya": "Kritis", "Tidak": "Nonkritis"})
    fig = px.timeline(
        chart, x_start="Mulai", x_end="Selesai", y="Aktivitas",
        color="Status", hover_data=["Kode", "Durasi", "ES", "EF", "LS", "LF", "Slack"],
        color_discrete_map={"Kritis": "#dc2626", "Nonkritis": "#2563eb"},
        title=title
    )
    fig.update_yaxes(autorange="reversed")
    fig.update_layout(xaxis_title="Waktu sejak proyek dimulai", yaxis_title="", height=max(450, 32 * len(chart)))
    return fig


def network_figure(graph, result_df):
    result_map = result_df.set_index("Kode").to_dict("index")

    # Mengatur posisi simpul agar lebih berjauhan
    try:
        pos = nx.nx_agraph.graphviz_layout(
            graph,
            prog="dot",
            args="-Gnodesep=1.5 -Granksep=2.0"
        )
    except Exception:
        pos = nx.spring_layout(
            graph,
            seed=7,
            k=2.5,
            iterations=200
        )

    # Memperbesar jarak koordinat antar-simpul
    pos = {
        node: (x * 1.8, y * 1.8)
        for node, (x, y) in pos.items()
    }

    edge_x, edge_y = [], []

    for u, v in graph.edges():
        x0, y0 = pos[u]
        x1, y1 = pos[v]

        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])

    fig = go.Figure()

    # Garis penghubung antaraktivitas
    fig.add_trace(go.Scatter(
        x=edge_x,
        y=edge_y,
        mode="lines",
        line=dict(color="#888888", width=1.5),
        hoverinfo="skip",
        showlegend=False
    ))

    node_x, node_y = [], []
    texts, colors, hover = [], [], []

    for node in graph.nodes():
        x, y = pos[node]
        row = result_map[node]

        node_x.append(x)
        node_y.append(y)

        texts.append(
            f"{node}<br>{row['Durasi']:g} hari"
        )

        colors.append(
            "#dc2626" if row["Kritis"] == "Ya"
            else "#2563eb"
        )

        hover.append(
            f"<b>{node} - {row['Aktivitas']}</b><br>"
            f"Durasi: {row['Durasi']:g} hari<br>"
            f"ES: {row['ES']:g} | EF: {row['EF']:g}<br>"
            f"LS: {row['LS']:g} | LF: {row['LF']:g}<br>"
            f"Slack: {row['Slack']:g}"
        )

    # Gambar simpul berbentuk lingkaran
    fig.add_trace(go.Scatter(
        x=node_x,
        y=node_y,
        mode="markers+text",
        text=texts,
        textposition="middle center",
        textfont=dict(
            color="white",
            size=12
        ),
        marker=dict(
            size=58,
            color=colors,
            line=dict(color="white", width=2)
        ),
        hovertext=hover,
        hoverinfo="text",
        showlegend=False
    ))

    # Panah arah ketergantungan aktivitas
    for u, v in graph.edges():
        x0, y0 = pos[u]
        x1, y1 = pos[v]

        fig.add_annotation(
            x=x1,
            y=y1,
            ax=x0,
            ay=y0,
            xref="x",
            yref="y",
            axref="x",
            ayref="y",
            showarrow=True,
            arrowhead=2,
            arrowsize=1.2,
            arrowwidth=1.5,
            arrowcolor="#888888",
            standoff=24,
            startstandoff=24
        )

    # Tampilan akhir jaringan proyek
    fig.update_layout(
        title=dict(
            text="Jaringan Aktivitas AON",
            font=dict(size=18)
        ),
        height=max(850, len(graph.nodes()) * 65),
        margin=dict(l=50, r=50, t=70, b=50),
        paper_bgcolor="white",
        plot_bgcolor="white",
        xaxis=dict(
            visible=False,
            showgrid=False,
            zeroline=False
        ),
        yaxis=dict(
            visible=False,
            showgrid=False,
            zeroline=False
        ),
        hovermode="closest"
    )

    return fig


def excel_report(project, activities, analysis, sim_records=None):
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        pd.DataFrame([{
            "ID Proyek": project.get("project_id", ""),
            "Nama Proyek": project.get("name", ""),
            "Deskripsi": project.get("description", ""),
            "Tanggal Mulai": str(project.get("start_date", "")),
            "Target Selesai": str(project.get("target_date", "")),
            "Satuan": project.get("unit", "")
        }]).to_excel(writer, index=False, sheet_name="Informasi Proyek")
        activities.to_excel(writer, index=False, sheet_name="Data Aktivitas")
        analysis["cpm"].to_excel(writer, index=False, sheet_name="Hasil CPM PERT")
        pd.DataFrame(analysis["cpm_paths"]).drop(columns=["Aktivitas"], errors="ignore").to_excel(
            writer, index=False, sheet_name="Jalur Kritis CPM"
        )
        pd.DataFrame(analysis["pert_paths"]).drop(columns=["Aktivitas"], errors="ignore").to_excel(
            writer, index=False, sheet_name="Jalur Kritis PERT"
        )
        if sim_records:
            pd.concat(sim_records, ignore_index=True).to_excel(writer, index=False, sheet_name="Perbandingan Simulasi")
    output.seek(0)
    return output.getvalue()
