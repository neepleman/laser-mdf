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

# --- perfis de material
# Os valores soltos acima são do MDF 3 mm (padrão, usados pelos projetos antigos).
# Projetos em outro material importam o perfil: from lib.maquina import ACRILICO2
class Material:
    def __init__(self, nome, T, SLOT_W, SHEET, calibrado, KERF=None, nota="",
                 KERF_DEDO=None, dedo_calibrado=False, nota_dedo=""):
        self.nome, self.T, self.SLOT_W, self.SHEET = nome, T, SLOT_W, SHEET
        self.calibrado, self.nota = calibrado, nota
        # kerf efetivo: rasgo desenhado + kerf = espessura real
        self.KERF = KERF if KERF is not None else round(T - SLOT_W, 3)
        # compensação dos encaixes de dedos (caixas). Calibrada à parte, com teste_encaixe/teste_dedos.py:
        # na prática não é igual ao kerf que sai do teste de rasgo.
        self.KERF_DEDO = KERF_DEDO if KERF_DEDO is not None else self.KERF
        self.dedo_calibrado, self.nota_dedo = dedo_calibrado, nota_dedo

    def __repr__(self):
        return f"{self.nome} (rasgo {self.SLOT_W} mm{'' if self.calibrado else ', PROVISÓRIO'})"


MDF3 = Material("MDF 3 mm", T=T, SLOT_W=SLOT_W, SHEET=SHEET, calibrado=True, KERF=KERF)
ACRILICO2 = Material("acrílico branco 2 mm", T=2.0, SLOT_W=1.6, SHEET=400, calibrado=True,
                     nota="calibrado em 2026-12-15 (régua 1,6–2,3: 1,6 entrou justo). "
                          "T = 2,0 nominal, não medido: se a chapa tiver outra espessura, o kerf muda",
                     KERF_DEDO=0.18, dedo_calibrado=True,
                     nota_dedo="dedos calibrados em 2026-12-16 (régua 0,00–0,33: o par 0,18 encaixou)")

ACRILICO2_PRETO = Material("acrílico preto brilhante 2 mm", T=2.0, SLOT_W=1.6, SHEET=400, calibrado=False,
                           nota="valores copiados do acrílico branco 2 mm; cortar a régua "
                                "teste_encaixe/teste_acrilico2_preto.svg para confirmar o rasgo no preto")
ACRILICO4 = Material("acrílico preto 4 mm", T=4.0, SLOT_W=3.6, SHEET=400, calibrado=False,
                     nota="sem calibração: SLOT_W, KERF e bolso da porca provisórios; cortar "
                          "teste_encaixe/teste_acrilico4.svg e teste_encaixe/teste_acrilico2_preto.svg")
# rasgo DESENHADO no acrílico 2 mm para receber uma chapa de acrílico 4 mm (nervuras); provisório
ACRILICO4.RASGO_NO_2MM = 3.6
# bolso DESENHADO da porca M3 (5,5 entre faces x 2,4 de altura) cortado no acrílico 4 mm; provisório
ACRILICO4.PORCA_M3 = (5.5, 2.4)
# furo DESENHADO de passagem do parafuso M3 (o corte alarga ~0,4); vale para acrílico 2 e 4 mm
FURO_M3 = 3.0

# --- estimativas
MDF_KG_M2 = 2.2           # peso aproximado do MDF 3 mm
