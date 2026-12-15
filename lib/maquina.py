"""
Calibração da máquina e do material. Todos os projetos importam daqui.
Ao trocar de lote de MDF ou ajustar o laser, rode teste_encaixe/gerar.py, corte e atualize.
Histórico e contexto em maquina.md.
"""

# --- material
T = 3.0            # espessura nominal do MDF (mm). TODO: medir com paquímetro
SHEET = 300        # chapa quadrada de 30 x 30 cm

# --- encaixe (calibrado no teste de 2026-12-03)
SLOT_W = 2.5       # largura DESENHADA de um rasgo onde entra uma chapa: 2,5 ficou justo (2,6 ficou largo)
KERF = 0.3         # estimado: kerf = espessura real - SLOT_W. Recalcular quando medir T
SLOT_CLR = 0.2     # folga extra no comprimento dos rasgos

# --- furo para palito de dente (2 mm) unindo camadas
PALITO_FURO = 1.8  # diâmetro DESENHADO: calibrado em 2026-12-03 (1,8 entrou bem justo)

# --- nesting
MARGIN = 3         # distância mínima da borda da chapa
GAP = 3            # distância mínima entre peças

# --- arquivo de corte
CUT_COLOR = "#FF0000"     # corte
REF_COLOR = "#0000FF"     # contorno da chapa / referência (NÃO cortar)
ENGRAVE_COLOR = "#000000" # gravação (preenchimento, modo scan/fill)
STROKE = 0.1              # espessura do traço (mm)

# --- estimativas
MDF_KG_M2 = 2.2           # peso aproximado do MDF 3 mm
