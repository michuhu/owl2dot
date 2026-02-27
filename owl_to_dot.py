from rdflib import Graph, RDF, RDFS, OWL, URIRef

def local_name(uri):
    if "#" in uri:
        return uri.split("#")[-1]
    else:
        return uri.split("/")[-1]

g = Graph()
g.parse("ONTOLOGY_NAME.rdf")

print("digraph Ontology {")
print('  rankdir=LR;')  # Left-to-Right (horizontal layout)
print('  size="11.0,8.0";')  # A4 landscape size in inches
print('  ratio=compress;')  # Compress to fit
print('  graph [splines=true, overlap=false];')
print('  node [fontsize=9, style=rounded];')  # Slightly smaller font

# ===== KLASY =====
classes = set(g.subjects(RDF.type, OWL.Class))

print('\n  // Classes')
for c in classes:
    print(f'  "{local_name(str(c))}" [shape=box, style=rounded];')

# ===== SUBCLASS RELATIONS =====
print('\n  // subclass relations')
for s, p, o in g.triples((None, RDFS.subClassOf, None)):
    if s in classes and o in classes:
        print(f'  "{local_name(str(s))}" -> "{local_name(str(o))}" [label="subClassOf"];')

# # ===== OBJECT PROPERTIES (CLASS LEVEL) =====
print('\n  // object properties between classes')
for prop in g.subjects(RDF.type, OWL.ObjectProperty):
    domains = list(g.objects(prop, RDFS.domain))
    ranges = list(g.objects(prop, RDFS.range))

    for d in domains:
        for r in ranges:
            if d in classes and r in classes:
                print(f'  "{local_name(str(d))}" -> "{local_name(str(r))}" '
                      f'[label="{local_name(str(prop))}"];')

# ===== INDIVIDUALS =====
print('\n  // Individuals')
individuals = set()

for s in g.subjects(RDF.type, None):
    if (s, RDF.type, OWL.Class) not in g and s not in classes:
        individuals.add(s)

for ind in individuals:
    print(f'  "{local_name(str(ind))}" [shape=ellipse];')

# ===== TYPE RELATIONS =====
print('\n  // rdf:type relations')
for s, p, o in g.triples((None, RDF.type, None)):
    if s in individuals and o in classes:
        print(f'  "{local_name(str(s))}" -> "{local_name(str(o))}" '
              f'[style=dashed, label="type"];')

# ===== RELATIONS BETWEEN INDIVIDUALS =====
print('\n  // object property assertions')
for s, p, o in g.triples((None, None, None)):
    if s in individuals and o in individuals:
        if (p, RDF.type, OWL.ObjectProperty) in g:
            print(f'  "{local_name(str(s))}" -> "{local_name(str(o))}" '
                  f'[label="{local_name(str(p))}"];')

print("}")