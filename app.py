import networkx as nx
import plotly.graph_objects as go
from dash import Dash, dcc, html, Input, Output, State, ctx
from collections import Counter
import json

f = open('pt-tree26.csv','r',encoding='utf-8')
fa = [x[:-1].split(',') for x in f]
headings = fa[0]
fa = fa[1:]
family = {}
for x in fa:
    family[x[2]]={'Name':x[1],'DoB':x[3],'DoD':x[4],'Layer':int(x[5]),'Parent1':x[7],'Parent2':x[9],1926:x[10],1911:x[11],1901:x[12],'Marriage':x[14],'Birth':x[15]}

for x in fa:
    if x[7]!='' and x[7] not in family:
        family[x[7]]={'Name':x[7],'DoB':'?','DoD':'?','Layer':int(x[5])+1,'Parent1':'','Parent2':'',1926:'',1911:'',1901:'','Marriage':'','Birth':''}
    if x[9]!='' and x[9] not in family:
        family[x[9]]={'Name':x[9],'DoB':'?','DoD':'?','Layer':int(x[5])+1,'Parent1':'','Parent2':'',1926:'',1911:'',1901:'','Marriage':'','Birth':''}


#print([x for x in family])
    

# 
layers = Counter([family[x]['Layer'] for x in family])
print(layers)
toplayer = max(layers)
families = {x:[] for x in layers}
# define families as the children that belong to a couple
# from here create a children node as an anchor for each sibling
family_created = []
for i in range(toplayer+1):
    for x in family:
        if family[x]['Layer']==i:
            if x not in family_created:
                family_created.append(x)
                tempfamily = {'children':[],'Parent1':'','Parent2':''}
                tempfamily['children'].append(x)
                for y in family:
                    if family[y]['Layer']==i:
                        if y not in family_created:
                            if y!=x:
                                if family[x]['Parent1']==family[y]['Parent1'] and family[x]['Parent1']!='':
                                    tempfamily['Parent1'] = family[x]['Parent1']
                                    if family[x]['Parent2']==family[y]['Parent2'] and family[x]['Parent2']!='':
                                        tempfamily['Parent2'] = family[x]['Parent2']
                                        if y not in tempfamily['children']:
                                            tempfamily['children'].append(y)
                                            family_created.append(y)
                if len(tempfamily['children'])==1:
                    tempfamily['Parent1'] = family[x]['Parent1']
                    tempfamily['Parent2'] = family[x]['Parent2']
                families[i].append(tempfamily)
#                 if x=='ew1':
#                     print('XXXX',i,tempfamily)
#                 if tempfamily['Parent2']=='ew1':
#                     print('YYYY',i,tempfamily)
            

positions = {}
connections = []
position_added = []
j = 0
for x in family:
    if family[x]['Layer'] == 0:
        positions[x]=((-1+j*2)*2**toplayer,0)
        j+=1
        position_added.append(x)
        
parent1s = []
parent2s = []

print("toplayer:", toplayer)
print("layers:", layers)
print("families keys:", list(families.keys()))

for i in range(toplayer+1):
    for x in families[i]:
        if x['Parent2']=='ew1':
            print(i,x)

        sibnode = ''.join(x['children'])
        xpos = sum([positions[y][0] for y in x['children']])/len(x['children'])
        ypos = i
        positions[sibnode]=(xpos,ypos)
        p1node = x['Parent1']
        p1pos = (xpos-2**(toplayer-i-2),ypos)
        p2node = x['Parent2']
        p2pos = (xpos+2**(toplayer-i-2),ypos)
        positions[p1node] = p1pos
        position_added.append(p1node)
        parent1s.append(p1node)
        positions[p2node] = p2pos
        position_added.append(p2node)
        parent2s.append(p2node)
        kids = len(x['children'])
        unit = (p2pos[0]-p1pos[0])/kids
        
        cursibs = [y for y in x['children']]
        start = 0
        for j in range(len(x['children'])):
            if cursibs[j] in parent1s:
                positions[cursibs[j]] = (p2pos[0]-0.5*unit,i)
                del cursibs[j]
                start = 0
                break
            elif cursibs[j] in parent2s:
                positions[cursibs[j]] = (p1pos[0]+0.5*unit,i)
                del cursibs[j]
                start = 1*unit
                break
        for j in range(len(cursibs)):
            positions[cursibs[j]] = (start+p1pos[0]+(0.5+j)*unit,i)
        if i+1 in families:
            for y in families[i+1]:
                if p1node in y['children']:
                    for thing in y['children']:
                        if thing not in position_added:
                            positions[thing] = (positions[p1node][0],positions[p1node][1])
                            position_added.append(thing)
                if p2node in y['children']:
                    for thing in y['children']:
                        if thing not in position_added:
                            positions[thing] = (positions[p2node][0],positions[p2node][1])
                            position_added.append(thing)


print("\nLayer 7 node positions:")
for n in family:
    if family[n]['Layer'] == 7:
        print(f"  {n}: {positions.get(n, 'MISSING')}")


G = nx.Graph()



for item in family:
    ls = []
    if family[item][1901] not in [' ','','n/a']:
        ls.append(('1901',family[item][1901]))
    if family[item][1911] not in [' ','','n/a']:
        ls.append(('1911',family[item][1911]))
    if family[item][1926] not in [' ','','n/a']:
        ls.append(('1926',family[item][1926]))
    if family[item]['Marriage'] not in [' ','','n/a']:
        ls.append(('Marriage',family[item]['Marriage']))
    if family[item]['Birth'] not in [' ','','n/a']:
        ls.append(('Birth',family[item]['Birth']))
    if item!='':
        G.add_node(item, label=family[item]['Name']+'\n'+family[item]['DoB']+'-'+family[item]['DoD'],links = ls)



for item in families:
    for x in families[item]:
        for thing in x['children']:
            if x['Parent1']!='' and x['Parent2']!='':
                G.add_node(thing+'up',label='')
                positions[thing+'up']=(positions[thing][0],positions[thing][1]+0.5)
                G.add_edge(thing,thing+'up')
        if x['Parent1']!='' and x['Parent2']!='':
            G.add_node(x['Parent1']+'down',label='')
            positions[x['Parent1']+'down']=(positions[x['Parent1']][0],positions[x['Parent1']][1]-0.5)
            G.add_edge(x['Parent1'],x['Parent1']+'down')
            G.add_node(x['Parent2']+'down',label='')
            positions[x['Parent2']+'down']=(positions[x['Parent2']][0],positions[x['Parent2']][1]-0.5)
            G.add_edge(x['Parent2'],x['Parent2']+'down')
            G.add_edge(x['Parent1']+'down',x['Parent2']+'down')

for x in family:
    if family[x]['Layer']==0:
        positions[x] = (positions[x][0]/2,0)
        positions[x+'up'] = (positions[x][0],0.5)


positions['pb1'] = (-16,0)
positions['pb1up'] = (-16,0.5)
positions['tb1'] = (12,0)
positions['tb1up'] = (12,0.5)
positions['nb1'] = (-28,1)
positions['nb1down'] = (-28,0.5)
positions['nb1up'] = (-28,1.5)
positions['ab1'] = (-36,1)
positions['ab1up'] = (-36,1.5)


#print(positions['ew1'])
#print(families['ew1'])

positions = {x:(positions[x][1],positions[x][0]) for x in positions}

label_nodes =     [n for n in G.nodes if G.nodes[n].get('label', '') != '' and positions.get(n)]
connector_nodes = [n for n in G.nodes if G.nodes[n].get('label', '') == '' and positions.get(n)]

def get_ancestors_and_family(G, family, person_id):
    # Start with ancestors
    ancestors = set()
    queue = [person_id]
    while queue:
        current = queue.pop()
        if current not in family or current in ancestors:
            continue
        ancestors.add(current)
        p1 = family[current].get('Parent1', '')
        p2 = family[current].get('Parent2', '')
        if p1 and p1 not in ancestors:
            queue.append(p1)
        if p2 and p2 not in ancestors:
            queue.append(p2)

    # Add siblings — anyone who shares both parents with the selected person
    p1 = family.get(person_id, {}).get('Parent1', '')
    p2 = family.get(person_id, {}).get('Parent2', '')
    if p1 and p2:
        for n in family:
            if n != person_id and family[n].get('Parent1') == p1 and family[n].get('Parent2') == p2:
                ancestors.add(n)

    # Add spouse — anyone who shares a child with the selected person
    children_of_person = [
        n for n in family
        if family[n].get('Parent1') == person_id or family[n].get('Parent2') == person_id
    ]
    for child in children_of_person:
        spouse1 = family[child].get('Parent1', '')
        spouse2 = family[child].get('Parent2', '')
        if spouse1 and spouse1 != person_id:
            ancestors.add(spouse1)
        if spouse2 and spouse2 != person_id:
            ancestors.add(spouse2)

    return ancestors

def make_shapes(filtered_labels, box_width=0.6, box_height=6):
    shapes = []
    for n in filtered_labels:
        x = positions[n][0]
        y = positions[n][1]
        shapes.append(dict(
            type='rect',
            x0=x - box_width/2,
            x1=x + box_width/2,
            y0=y - box_height/2,
            y1=y + box_height/2,
            fillcolor='#fafaff',
            line=dict(color='#fafaff', width=1),
            layer='below'
        ))
    return shapes


def build_traces(selected_nodes):
    """Build traces showing only selected_nodes and edges between them."""
    filtered_labels = [n for n in label_nodes if n in selected_nodes]
    filtered_connectors = [n for n in connector_nodes if n in selected_nodes]

    # Only include edges where both endpoints are in selected_nodes
    ex, ey = [], []
    for u, v in G.edges():
        pu = positions.get(u)
        pv = positions.get(v)
        if pu and pv and u in selected_nodes and v in selected_nodes:
            ex += [pu[0], pv[0], None]
            ey += [pu[1], pv[1], None]

    et = go.Scatter(x=ex, y=ey, mode='lines',
                    line=dict(color='#fafafa', width=8), hoverinfo='none')

    lt = go.Scatter(
        x=[positions[n][0] for n in filtered_labels],
        y=[positions[n][1] for n in filtered_labels],
        mode='text',
        text=[G.nodes[n]['label'].replace('\n', '<br>') for n in filtered_labels],
        textfont=dict(size=18, color='#444444', family='Arial'),
        hovertext=[G.nodes[n]['label'].replace('\n', ' ') for n in filtered_labels],
        hoverinfo='text'
    )

    ct = go.Scatter(
        x=[positions[n][0] for n in filtered_connectors],
        y=[positions[n][1] for n in filtered_connectors],
        mode='markers',
        marker=dict(size=8, color='#fafafa'),
        hoverinfo='none'
    )

    kt = go.Scatter(
        x=[positions[n][0] for n in filtered_labels],
        y=[positions[n][1] for n in filtered_labels],
        mode='markers',
        marker=dict(
            size=1,
            color='rgba(0,0,0,0)',
        ),
        hovertext=[G.nodes[n]['label'].replace('\n', ' ') for n in filtered_labels],
        hoverinfo='text',
        showlegend=False
    )

    shapes = make_shapes(filtered_labels, box_width, box_height)

    return et, ct, kt, lt, filtered_labels, shapes









# --- build traces ---
edge_x, edge_y = [], []
for u, v in G.edges():
    pu = positions.get(u)
    pv = positions.get(v)
    if pu and pv:
        edge_x += [pu[0], pv[0], None]
        edge_y += [pu[1], pv[1], None]

edge_trace = go.Scatter(x=edge_x, y=edge_y, mode='lines',
                        line=dict(color='#fafaff', width=8), hoverinfo='none')

label_trace = go.Scatter(
    x=[positions[n][0] for n in label_nodes],
    y=[positions[n][1] for n in label_nodes],
    mode='text',
    text=[G.nodes[n]['label'].replace('\n', '<br>') for n in label_nodes],
    textfont=dict(size=16, color='black', family='Calibri'),
    hovertext=[G.nodes[n]['label'].replace('\n', ' ') for n in label_nodes],
    hoverinfo='text'
)

click_trace = go.Scatter(
    x=[positions[n][0] for n in label_nodes],
    y=[positions[n][1] for n in label_nodes],
    mode='markers',
    marker=dict(size=40, color='rgba(0,0,0,0)'),  # fully transparent
    hovertext=[G.nodes[n]['label'].replace('\n', ' ') for n in label_nodes],
    hoverinfo='text',
    showlegend=False
)

connector_trace = go.Scatter(
    x=[positions[n][0] for n in connector_nodes],
    y=[positions[n][1] for n in connector_nodes],
    mode='markers',
    marker=dict(size=8, color='#fafaff'),
    hoverinfo='none'
)

all_y = [y for y in label_trace.y if y is not None]
all_x = [x for x in label_trace.x if x is not None]

y_min = min(all_y)
y_max = max(all_y)
x_min = min(all_x)
x_max = max(all_x)
x_pad = (x_max - x_min) * 0.05
y_pad = (y_max - y_min) * 0.05

print("trace y range:", y_min, "to", y_max)
print("trace x range:", x_min, "to", x_max)

# Show the middle third of the tree on load
x_centre = (x_max + x_min) / 2
y_centre = (y_max + y_min) / 2
x_half = (x_max - x_min) / 1.5   # divide by 6 = show 1/3 of width
y_half = (y_max - y_min) / 3

initial_x_range = [x_min-0.5, x_half]
initial_y_range = [y_centre - y_half, y_centre + y_half]

print("initial_x_range:", initial_x_range)
print("initial_y_range:", initial_y_range)

print("initial x range:", initial_x_range)
print("initial y range:", initial_y_range)





fig = go.Figure(
    data=[edge_trace, connector_trace, click_trace, label_trace],
    layout=go.Layout(
        showlegend=False,
        hovermode='closest',
        shapes=make_shapes(label_nodes),
        xaxis=dict(
            showgrid=False, zeroline=False, showticklabels=False,
            range=initial_x_range
        ),
        yaxis=dict(
            showgrid=False, zeroline=False, showticklabels=False,
            range=initial_y_range
        ),
        plot_bgcolor='#f0f0f0',
        paper_bgcolor='#f0f0f0',
        margin=dict(l=10, r=10, t=10, b=10),
        dragmode = 'pan',
        
    )
)

# --- node data for popup: pointIndex -> label + links ---
node_data = {
    str(i): {
        'label': G.nodes[n]['label'].replace('\n', ' '),
        'links': G.nodes[n].get('links', [])
    }
    for i, n in enumerate(label_nodes)
}

# --- panel style (reused in multiple places) ---
PANEL_STYLE = {
    'position':        'fixed',
    'top':             '20px',
    'right':           '20px',
    'backgroundColor': 'white',
    'border':          '1px solid #ccc',
    'borderRadius':    '8px',
    'padding':         '16px',
    'minWidth':        '200px',
    'boxShadow':       '2px 2px 8px rgba(0,0,0,0.2)',
    'zIndex':          '1000',
}

all_node_data = {}
for n in label_nodes:
    all_node_data[n] = {
        'label': G.nodes[n]['label'].replace('\n', ' '),
        'links': G.nodes[n].get('links', []),
        'parent1': family.get(n, {}).get('Parent1', ''),
        'parent2': family.get(n, {}).get('Parent2', ''),
    }

# Build edge list for JS
edge_list = [[u, v] for u, v in G.edges() if positions.get(u) and positions.get(v)]

# Build full position data for JS
pos_data = {n: list(positions[n]) for n in positions if positions[n]}

all_node_data_js = json.dumps(all_node_data)
edge_list_js = json.dumps(edge_list)
pos_data_js = json.dumps(pos_data)
label_nodes_js = json.dumps(label_nodes)
connector_nodes_js = json.dumps(connector_nodes)
person_options_js = json.dumps([
    {'label': family[n]['Name'].replace('\n', ' '), 'value': n}
    for n in family if n in label_nodes
])

html_content = fig.to_html(include_plotlyjs='cdn', full_html=False, div_id='family-tree')

filter_and_popup_js = (
    "<script>\n"
    "var allNodeData = " + all_node_data_js + ";\n"
    "var edgeList = " + edge_list_js + ";\n"
    "var posData = " + pos_data_js + ";\n"
    "var labelNodes = " + label_nodes_js + ";\n"
    "var connectorNodes = " + connector_nodes_js + ";\n"
    "var personOptions = " + person_options_js + ";\n"
    "\n"
    "// Populate dropdown\n"
    "var sel = document.getElementById('person-select');\n"
    "personOptions.sort(function(a,b){return a.label.localeCompare(b.label);});\n"
    "personOptions.forEach(function(p){\n"
    "    var opt = document.createElement('option');\n"
    "    opt.value = p.value; opt.text = p.label;\n"
    "    sel.appendChild(opt);\n"
    "});\n"
    "\n"
    "function getAncestorsAndFamily(personId) {\n"
    "    var visible = {};\n"
    "    var queue = [personId];\n"
    "    while (queue.length > 0) {\n"
    "        var current = queue.pop();\n"
    "        if (visible[current] || !allNodeData[current]) continue;\n"
    "        visible[current] = true;\n"
    "        var p1 = allNodeData[current].parent1;\n"
    "        var p2 = allNodeData[current].parent2;\n"
    "        if (p1 && !visible[p1]) queue.push(p1);\n"
    "        if (p2 && !visible[p2]) queue.push(p2);\n"
    "    }\n"
    "    // Add siblings\n"
    "    var myP1 = allNodeData[personId] ? allNodeData[personId].parent1 : '';\n"
    "    var myP2 = allNodeData[personId] ? allNodeData[personId].parent2 : '';\n"
    "    if (myP1 && myP2) {\n"
    "        Object.keys(allNodeData).forEach(function(n) {\n"
    "            if (n !== personId && allNodeData[n].parent1 === myP1 && allNodeData[n].parent2 === myP2)\n"
    "                visible[n] = true;\n"
    "        });\n"
    "    }\n"
    "    // Add spouse\n"
    "    Object.keys(allNodeData).forEach(function(n) {\n"
    "        var p1 = allNodeData[n].parent1;\n"
    "        var p2 = allNodeData[n].parent2;\n"
    "        if (p1 === personId && p2) visible[p2] = true;\n"
    "        if (p2 === personId && p1) visible[p1] = true;\n"
    "    });\n"
    "    return visible;\n"
    "}\n"
    "\n"
    "function buildTraces(visibleNodes) {\n"
    "    var filteredLabels = labelNodes.filter(function(n){ return visibleNodes[n]; });\n"
    "    var filteredConnectors = connectorNodes.filter(function(n){ return visibleNodes[n]; });\n"
    "\n"
    "    // Cascade connector nodes\n"
    "    var changed = true;\n"
    "    while (changed) {\n"
    "        changed = false;\n"
    "        connectorNodes.forEach(function(n) {\n"
    "            if (!visibleNodes[n]) {\n"
    "                var hasVisibleNeighbour = edgeList.some(function(e) {\n"
    "                    return (e[0] === n && visibleNodes[e[1]]) || (e[1] === n && visibleNodes[e[0]]);\n"
    "                });\n"
    "                if (hasVisibleNeighbour) { visibleNodes[n] = true; changed = true; }\n"
    "            }\n"
    "        });\n"
    "        filteredConnectors = connectorNodes.filter(function(n){ return visibleNodes[n]; });\n"
    "    }\n"
    "\n"
    "    var ex = [], ey = [];\n"
    "    edgeList.forEach(function(e) {\n"
    "        if (visibleNodes[e[0]] && visibleNodes[e[1]] && posData[e[0]] && posData[e[1]]) {\n"
    "            ex.push(posData[e[0]][0], posData[e[1]][0], null);\n"
    "            ey.push(-posData[e[0]][1], -posData[e[1]][1], null);\n"
    "        }\n"
    "    });\n"
    "\n"
    "    var lx = filteredLabels.map(function(n){return posData[n][0];});\n"
    "    var ly = filteredLabels.map(function(n){return -posData[n][1];});\n"
    "    var lt = filteredLabels.map(function(n){return allNodeData[n].label.replace(/ /g,'<br>');});\n"
    "    var lh = filteredLabels.map(function(n){return allNodeData[n].label;});\n"
    "\n"
    "    var cx = filteredConnectors.map(function(n){return posData[n][0];});\n"
    "    var cy = filteredConnectors.map(function(n){return -posData[n][1];});\n"
    "\n"
    "    return {ex:ex, ey:ey, lx:lx, ly:ly, lt:lt, lh:lh, cx:cx, cy:cy,\n"
    "            filteredLabels:filteredLabels};\n"
    "}\n"
    "\n"
    "function updateGraph(selectedPerson) {\n"
    "    var visibleNodes = {};\n"
    "    if (!selectedPerson) {\n"
    "        labelNodes.forEach(function(n){ visibleNodes[n] = true; });\n"
    "        connectorNodes.forEach(function(n){ visibleNodes[n] = true; });\n"
    "    } else {\n"
    "        visibleNodes = getAncestorsAndFamily(selectedPerson);\n"
    "    }\n"
    "    var t = buildTraces(visibleNodes);\n"
    "\n"
    "    var update = {\n"
    "        x: [t.ex, t.cx, t.lx, t.lx],\n"
    "        y: [t.ey, t.cy, t.ly, t.ly],\n"
    "        text: [[], [], t.lt, []],\n"
    "        hovertext: [[], [], t.lh, t.lh],\n"
    "    };\n"
    "    currentFilteredLabels = t.filteredLabels;\n"
    "    Plotly.restyle('family-tree', update, [0, 1, 2, 3]);\n"
    "}\n"
    "\n"
    "var currentFilteredLabels = labelNodes.slice();\n"
    "sel.addEventListener('change', function(){ updateGraph(this.value || null); });\n"
    "\n"
    "// Popup\n"
    "var graph = document.getElementById('family-tree');\n"
    "graph.on('plotly_click', function(data) {\n"
    "    var pt = data.points[0];\n"
    "    if (pt.curveNumber !== 3) return;\n"
    "    var n = currentFilteredLabels[pt.pointIndex];\n"
    "    var node = allNodeData[n];\n"
    "    if (!node) return;\n"
    "    var links = node.links.map(function(l) {\n"
    "        return '<li><a href=\"' + l[1] + '\" target=\"_blank\" style=\"color:steelblue\">' + l[0] + '</a></li>';\n"
    "    }).join('');\n"
    "    document.getElementById('popup-content').innerHTML =\n"
    "        '<h4 style=\"margin-top:0\">' + node.label + '</h4><hr>' +\n"
    "        (links ? '<ul>' + links + '</ul>' : '<p>No links available.</p>');\n"
    "    document.getElementById('popup').style.display = 'block';\n"
    "});\n"
    "</script>\n"
)

popup_html = (
    '<div id="popup" style="display:none; position:fixed; top:20px; right:20px;'
    ' background:white; border:1px solid #ccc; border-radius:8px; padding:16px;'
    ' min-width:200px; box-shadow:2px 2px 8px rgba(0,0,0,0.2); z-index:1000;">'
    '<div id="popup-content"></div>'
    '<button onclick="document.getElementById(\'popup\').style.display=\'none\'"'
    ' style="margin-top:8px; cursor:pointer">Close</button>'
    '</div>'
)

filter_bar = (
    '<div style="padding:10px; background:#f8f8f8; border-bottom:1px solid #ddd;">'
    '<label style="margin-right:10px; font-weight:bold; font-family:Arial">Show ancestors of: </label>'
    '<select id="person-select" style="width:300px; font-family:Arial; padding:4px;">'
    '<option value="">-- Show all --</option>'
    '</select>'
    '</div>'
)

full_html = (
    "<!DOCTYPE html>\n"
    "<html>\n"
    "<head><meta charset='utf-8'><title>Family Tree</title>\n"
    "<style>\n"
    "body{margin:0;padding:0;font-family:Arial;}\n"
    "#family-tree{height:calc(100vh - 50px);width:100vw;}\n"
    "</style>\n"
    "</head>\n"
    "<body>\n"
    + filter_bar
    + html_content
    + popup_html
    + filter_and_popup_js
    + "</body>\n</html>\n"
)

# with open('family_tree.html', 'w', encoding='utf-8') as f:
#     f.write(full_html)
# 
# print("Saved to family_tree.html")



app = Dash(__name__, title='PT Family Tree')

person_options = [
    {'label': family[n]['Name'].replace('\n', ' '), 'value': n}
    for n in family if n in label_nodes
]
person_options.sort(key=lambda x: x['label'])

app.layout = html.Div([
    # Filter bar at the top
    html.Div([
        html.Label('Show ancestors of: ', style={'marginRight': '10px', 'fontWeight': 'bold','font-family':'Arial',}),
        dcc.Dropdown(
            id='person-filter',
            options=person_options,
            value=None,
            placeholder='Select a person (or leave blank for all)',
            clearable=True,
            style={'width': '400px', 'display': 'inline-block'}
        ),
    ], style={'padding': '10px', 'backgroundColor': '#ede8d0', 'borderBottom': '2px solid #000'}),

    dcc.Graph(
        id='family-tree',
        figure=fig,
        style={'height': 'calc(90vh - 5px)','width':'calc(150vw-5px)','backgroundColor':'#f0f0f0'},
        config={'scrollZoom': True}
    ),
    html.Div(
        id='node-panel',
        style={**PANEL_STYLE, 'display': 'none'},
        children=[
            html.Div(id='panel-content'),
            html.Button('Close', id='close-btn',
                        style={'marginTop': '8px', 'cursor': 'pointer'})
        ]
    ),
    html.Div(id='node-data-store', style={'display': 'none'},
             children=json.dumps(node_data)),
    dcc.Store(id='panel-open', data=False)
],style={'backgroundColor':'#222200'})

@app.callback(
    Output('family-tree', 'figure'),
    Output('node-data-store', 'children'),
    Input('person-filter', 'value'),
    prevent_initial_call=True
)

def filter_tree(selected_person):
    if selected_person is None:
        visible = set(G.nodes)
    else:
        ancestors = get_ancestors_and_family(G, family, selected_person)
        visible = set(ancestors)
        changed = True
        while changed:
            changed = False
            for n in connector_nodes:
                if n not in visible:
                    neighbours = list(G.neighbors(n))
                    if any(nb in visible for nb in neighbours):
                        visible.add(n)
                        changed = True

    et, ct, kt, lt, fl, shapes = build_traces(visible)

    # Recalculate ranges from filtered nodes only
    filtered_x = [positions[n][0] for n in fl if positions.get(n)]
    filtered_y = [positions[n][1] for n in fl if positions.get(n)]

    if filtered_x and filtered_y:
        fx_min, fx_max = min(filtered_x), max(filtered_x)
        fy_min, fy_max = min(filtered_y), max(filtered_y)
        fx_pad = max((fx_max - fx_min) * 0.1, 2)  # minimum padding of 2
        fy_pad = max((fy_max - fy_min) * 0.1, 2)
    else:
        fx_min, fx_max = x_min, x_max
        fy_min, fy_max = y_min, y_max
        fx_pad, fy_pad = x_pad, y_pad

    new_fig = go.Figure(
        data=[et, ct, kt, lt],
        layout=go.Layout(
            showlegend=False,
            hovermode='closest',
            shapes=shapes,
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False,
                       range=[fx_min - fx_pad, fx_max + fx_pad]),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False,
                       range=[fy_min - fy_pad, fy_max + fy_pad]),
            plot_bgcolor='#f0f0f0',
            paper_bgcolor='#f0f0f0',
            margin=dict(l=20, r=20, t=20, b=20),
            dragmode = 'pan',
        )
    )

    new_node_data = {
        str(i): {
            'label': G.nodes[n]['label'].replace('\n', ' '),
            'links': G.nodes[n].get('links', [])
        }
        for i, n in enumerate(fl)
    }

    return new_fig, json.dumps(new_node_data)

@app.callback(
    Output('node-panel', 'style'),
    Output('panel-content', 'children'),
    Output('panel-open', 'data'),
    Input('family-tree', 'clickData'),
    Input('close-btn', 'n_clicks'),
    State('node-data-store', 'children'),
    State('panel-open', 'data'),
    prevent_initial_call=True
)


def manage_panel(clickData, close_clicks, node_data_json, panel_open):
    triggered = ctx.triggered_id

    if triggered == 'close-btn':
        return {**PANEL_STYLE, 'display': 'none'}, [], False

    if triggered == 'family-tree' and clickData:
        pt = clickData['points'][0]

        if pt.get('curveNumber') != 2:
            from dash.exceptions import PreventUpdate
            raise PreventUpdate

        idx = str(pt.get('pointIndex', -1))
        data = json.loads(node_data_json)

        if idx not in data:
            from dash.exceptions import PreventUpdate
            raise PreventUpdate

        node = data[idx]
        links = node.get('links', [])

        content = [
            html.H4(node['label'], style={'marginTop': '0'}),
            html.Hr(),
            html.Ul([
                html.Li(html.A(text, href=url, target='_blank',
                               style={'color': 'steelblue'}))
                for text, url in links
            ]) if links else html.P('No links available.'),
        ]

        return {**PANEL_STYLE, 'display': 'block'}, content, True

    from dash.exceptions import PreventUpdate
    raise PreventUpdate


for n in label_nodes[:6]:
    print(n, positions[n])

if __name__ == '__main__':
    app.run(debug=False, host='127.0.0.1', port=8080)
