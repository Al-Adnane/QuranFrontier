"""
Hadith Mathematics Visualization Dashboard

Interactive dashboard for visualizing mathematical analysis results.
Built with Plotly Dash for interactive web interface.

Author: QuranFrontier Team
Date: March 16, 2026
"""

import dash
from dash import dcc, html, Input, Output
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
import json
from pathlib import Path
import networkx as nx

# Initialize Dash app
app = dash.Dash(__name__, suppress_callback_exceptions=True)
app.title = "Hadith Mathematics Dashboard"

# ============================================================================
# DATA LOADING
# ============================================================================

def load_extraction_data():
    """Load extraction results"""
    data_dir = Path("hadith/data/extracted_knowledge")
    
    # Load comprehensive extraction
    extraction_file = data_dir / "comprehensive_extraction.json"
    if extraction_file.exists():
        with open(extraction_file, 'r', encoding='utf-8') as f:
            extraction_data = json.load(f)
    else:
        extraction_data = {"extractions": []}
    
    # Load advanced integration
    advanced_file = Path("hadith/data/complete_advanced_models/complete_advanced_integration.json")
    if advanced_file.exists():
        with open(advanced_file, 'r', encoding='utf-8') as f:
            advanced_data = json.load(f)
    else:
        advanced_data = {}
    
    return extraction_data, advanced_data

def load_verification_data():
    """Load verification results"""
    verification_file = Path("hadith/data/verification_reports/verification_summary.json")
    if verification_file.exists():
        with open(verification_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

# ============================================================================
# VISUALIZATION COMPONENTS
# ============================================================================

def create_extraction_summary_chart(extraction_data):
    """Create bar chart of extractions by category"""
    extractions = extraction_data.get("extractions", [])
    
    # Count by category
    category_counts = {}
    for ext in extractions:
        cat = ext.get("category", "unknown")
        category_counts[cat] = category_counts.get(cat, 0) + 1
    
    # Create dataframe
    df = pd.DataFrame({
        "Category": list(category_counts.keys()),
        "Count": list(category_counts.values())
    })
    
    # Create chart
    fig = px.bar(
        df, 
        x="Category", 
        y="Count",
        title="Extractions by Category",
        color="Count",
        color_continuous_scale="Blues"
    )
    
    fig.update_layout(
        xaxis_title="Category",
        yaxis_title="Number of Extractions",
        height=400
    )
    
    return fig

def create_grade_distribution_chart(extraction_data):
    """Create pie chart of grade distribution"""
    extractions = extraction_data.get("extractions", [])
    
    # Count grades
    grade_counts = {}
    for ext in extractions:
        if ext.get("category") == "grading":
            grade = ext.get("subcategory", "unknown")
            grade_counts[grade] = grade_counts.get(grade, 0) + 1
    
    # Create dataframe
    df = pd.DataFrame({
        "Grade": list(grade_counts.keys()),
        "Count": list(grade_counts.values())
    })
    
    # Create chart
    fig = px.pie(
        df,
        values="Count",
        names="Grade",
        title="Grade Distribution"
    )
    
    fig.update_layout(height=400)
    
    return fig

def create_integration_metrics_chart(advanced_data):
    """Create radar chart of integration metrics"""
    metrics = advanced_data.get("integration_metrics", {})
    
    # Create dataframe
    df = pd.DataFrame({
        "Metric": list(metrics.keys()),
        "Score": list(metrics.values())
    })
    
    # Create chart
    fig = px.line_polar(
        df,
        r="Score",
        theta="Metric",
        line_close=True,
        title="Integration Metrics",
        range_r=[0, 1]
    )
    
    fig.update_layout(height=400)
    
    return fig

def create_narrator_network_graph(extraction_data):
    """Create network graph of narrator relationships"""
    # Create sample network (would use real data in production)
    G = nx.DiGraph()
    
    # Add sample nodes
    narrators = ["Narrator_A", "Narrator_B", "Narrator_C", "Narrator_D", "Narrator_E"]
    for narrator in narrators:
        G.add_node(narrator, reliability=np.random.uniform(0.7, 1.0))
    
    # Add sample edges
    edges = [
        ("Narrator_A", "Narrator_B"),
        ("Narrator_A", "Narrator_C"),
        ("Narrator_B", "Narrator_D"),
        ("Narrator_C", "Narrator_D"),
        ("Narrator_D", "Narrator_E")
    ]
    G.add_edges_from(edges)
    
    # Create positions
    pos = nx.spring_layout(G, seed=42)
    
    # Create edge trace
    edge_x, edge_y = [], []
    for edge in G.edges():
        x0, y0 = pos[edge[0]]
        x1, y1 = pos[edge[1]]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])
    
    edge_trace = go.Scatter(
        x=edge_x, y=edge_y,
        line=dict(width=0.5, color='#888'),
        hoverinfo='none',
        mode='lines'
    )
    
    # Create node trace
    node_x, node_y = [], []
    node_colors = []
    node_text = []
    
    for node in G.nodes():
        x, y = pos[node]
        node_x.append(x)
        node_y.append(y)
        reliability = G.nodes[node].get('reliability', 0.5)
        node_colors.append(reliability)
        node_text.append(f"{node}<br>Reliability: {reliability:.2f}")
    
    node_trace = go.Scatter(
        x=node_x, y=node_y,
        mode='markers+text',
        hoverinfo='text',
        text=list(G.nodes()),
        textposition="top center",
        marker=dict(
            showscale=True,
            colorscale='Blues',
            reversescale=True,
            color=node_colors,
            size=20,
            colorbar=dict(
                thickness=15,
                title='Reliability',
                xanchor='left',
                titleside='right'
            ),
            line_width=2
        ),
        hovertext=node_text
    )
    
    # Create figure
    fig = go.Figure(
        data=[edge_trace, node_trace],
        layout=go.Layout(
            title='Narrator Network',
            showlegend=False,
            hovermode='closest',
            margin=dict(b=20,l=5,r=5,t=40),
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)
        )
    )
    
    fig.update_layout(height=500)
    
    return fig

def create_verification_gauge(verification_data):
    """Create gauge chart for verification score"""
    overall_score = verification_data.get("overall_score", 0)
    
    fig = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = overall_score * 100,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "Verification Score", 'font': {'size': 24}},
        delta = {'reference': 90, 'increasing': {'color': "RebeccaPurple"}},
        gauge = {
            'axis': {'range': [None, 100]},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [0, 50], 'color': "lightgray"},
                {'range': [50, 75], 'color': "gray"},
                {'range': [75, 90], 'color': "lightgreen"},
                {'range': [90, 100], 'color': "green"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 90
            }
        }
    ))
    
    fig.update_layout(height=400)
    
    return fig

def create_progress_chart(ocr_progress):
    """Create progress chart for OCR completion"""
    # Sample data (would use real progress in production)
    df = pd.DataFrame({
        "Stage": ["OCR", "Extraction", "Integration", "Verification"],
        "Progress": [ocr_progress, 100, 100, 94.7]
    })
    
    fig = px.bar(
        df,
        x="Stage",
        y="Progress",
        title="Pipeline Progress",
        color="Progress",
        color_continuous_scale="RdYlGn",
        range_y=[0, 100]
    )
    
    fig.update_layout(height=400)
    
    return fig

# ============================================================================
# DASHBOARD LAYOUT
# ============================================================================

app.layout = html.Div([
    # Header
    html.Div([
        html.H1(
            "Hadith Mathematics Dashboard",
            style={'textAlign': 'center', 'color': '#2c3e50'}
        ),
        html.P(
            "Interactive visualization of mathematical formalization results",
            style={'textAlign': 'center', 'color': '#7f8c8d'}
        )
    ], style={'padding': '20px', 'backgroundColor': '#ecf0f1'}),
    
    # Progress Bar
    html.Div([
        html.H3("OCR Progress", style={'textAlign': 'center'}),
        dcc.Graph(id='progress-chart', figure=create_progress_chart(9))
    ], style={'padding': '20px'}),
    
    # Main Dashboard
    html.Div([
        # Left Column
        html.Div([
            html.Div([
                dcc.Graph(id='extraction-chart', figure=create_extraction_summary_chart({"extractions": []}))
            ], style={'display': 'inline-block', 'width': '50%'}),
            
            html.Div([
                dcc.Graph(id='grade-chart', figure=create_grade_distribution_chart({"extractions": []}))
            ], style={'display': 'inline-block', 'width': '50%'})
        ], style={'width': '100%', 'display': 'inline-block'}),
        
        # Middle Row
        html.Div([
            html.Div([
                dcc.Graph(id='integration-chart', figure=create_integration_metrics_chart({}))
            ], style={'display': 'inline-block', 'width': '50%'}),
            
            html.Div([
                dcc.Graph(id='verification-gauge', figure=create_verification_gauge({}))
            ], style={'display': 'inline-block', 'width': '50%'})
        ], style={'width': '100%', 'display': 'inline-block'}),
        
        # Network Graph
        html.Div([
            dcc.Graph(id='network-graph', figure=create_narrator_network_graph({"extractions": []}))
        ], style={'width': '100%', 'display': 'inline-block'})
    ], style={'padding': '20px'}),
    
    # Statistics Panel
    html.Div([
        html.H3("Key Statistics", style={'textAlign': 'center'}),
        html.Div([
            html.Div([
                html.H4(id='stat-extractions', children="0"),
                html.P("Total Extractions")
            ], style={'display': 'inline-block', 'width': '25%', 'textAlign': 'center'}),
            
            html.Div([
                html.H4(id='stat-models', children="17"),
                html.P("Mathematical Models")
            ], style={'display': 'inline-block', 'width': '25%', 'textAlign': 'center'}),
            
            html.Div([
                html.H4(id='stat-verification', children="94.7%"),
                html.P("Verification Score")
            ], style={'display': 'inline-block', 'width': '25%', 'textAlign': 'center'}),
            
            html.Div([
                html.H4(id='stat-integration', children="55.2%"),
                html.P("Integration Score")
            ], style={'display': 'inline-block', 'width': '25%', 'textAlign': 'center'})
        ])
    ], style={'padding': '20px', 'backgroundColor': '#ecf0f1'})
])

# ============================================================================
# CALLBACKS
# ============================================================================

@app.callback(
    [Output('extraction-chart', 'figure'),
     Output('grade-chart', 'figure'),
     Output('integration-chart', 'figure'),
     Output('verification-gauge', 'figure'),
     Output('network-graph', 'figure'),
     Output('progress-chart', 'figure'),
     Output('stat-extractions', 'children'),
     Output('stat-integration', 'children')],
    [Input('stat-extractions', 'children')]  # Dummy trigger for demo
)
def update_dashboard(dummy):
    """Update dashboard with latest data"""
    # Load data
    extraction_data, advanced_data = load_extraction_data()
    verification_data = load_verification_data()
    
    # Update figures
    extraction_fig = create_extraction_summary_chart(extraction_data)
    grade_fig = create_grade_distribution_chart(extraction_data)
    integration_fig = create_integration_metrics_chart(advanced_data)
    verification_fig = create_verification_gauge(verification_data)
    network_fig = create_narrator_network_graph(extraction_data)
    
    # Calculate OCR progress
    ocr_dir = Path("hadith/data/books/alalbany_library/ocr_output")
    ocr_count = len(list(ocr_dir.glob("*.txt"))) if ocr_dir.exists() else 0
    ocr_progress = (ocr_count / 200) * 100
    progress_fig = create_progress_chart(ocr_progress)
    
    # Update statistics
    total_extractions = len(extraction_data.get("extractions", []))
    integration_score = advanced_data.get("integration_metrics", {}).get("overall_integration_score", 0)
    integration_score_str = f"{integration_score * 100:.1f}%"
    
    return (
        extraction_fig,
        grade_fig,
        integration_fig,
        verification_fig,
        network_fig,
        progress_fig,
        str(total_extractions),
        integration_score_str
    )

# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    print("="*80)
    print("HADITH MATHEMATICS VISUALIZATION DASHBOARD")
    print("="*80)
    print("Starting dashboard server...")
    print("Access at: http://localhost:8050")
    print("Press Ctrl+C to stop")
    print("="*80)
    
    app.run_server(debug=True, host='0.0.0.0', port=8050)
