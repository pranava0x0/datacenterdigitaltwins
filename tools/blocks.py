"""Building blocks shared between twins: the GB300 NVL72 rack.

Used by every twin. A twin can pass hero=fn to draw one compute tray in detail: fn(y, front) is called in place
of the plain box for the compute tray at U 30.
"""
U = 0.04445
TRAY_W, TRAY_D, BASE = 0.535, 0.766, 0.085
# Bottom-up U allocation. Tray counts are confirmed; U positions are an estimate (no U map is published).
RACK_LAYOUT = [("blank", 8), ("pshelf", 4), ("blank", 1), ("compute", 8), ("nvswitch", 9), ("compute", 10),
               ("blank", 1), ("pshelf", 4), ("oob", 2), ("blank", 1)]
# Vera Rubin NVL72 on an MGX 1.2 frame: four 110 kW power shelves (3+1, Schneider RD115) instead of eight 33 kW ones.
# Tray counts as for GB300 (18 compute, 9 switch); U positions are an estimate.
VR_RACK_LAYOUT = [("blank", 8), ("pshelf", 2), ("blank", 3), ("compute", 8), ("nvswitch", 9), ("compute", 10),
                  ("blank", 3), ("pshelf", 2), ("oob", 2), ("blank", 1)]


def define_rack_types(t, frame_label="MGX rack frame, 48U", frame_spec="600 x 1068 x 2294 mm; about 1,500 kg populated (reported)"):
    d = t.deftype
    d("frame", frame_label, "it", (0.10, 0.11, 0.12), bom="mgx-rack-frame", spec=frame_spec, confidence="confirmed")
    d("compute", "Compute tray: 4 B300 GPUs, 2 Grace CPUs", "it", (0.20, 0.22, 0.25), bom="tray-integration-assembly",
      spec="1U, 29 kg, liquid cooled; 18 per rack", confidence="confirmed")
    d("nvswitch", "NVLink switch tray", "it", (0.46, 0.73, 0.0), bom="nvlink-switch-tray-pcb", spec="1U, 2 NVSwitch ASICs, 17 kg; 9 per rack", confidence="confirmed")
    d("cartridge", "NVLink copper cable cartridge", "it", (0.80, 0.50, 0.22), bom="nvlink-backplane-cartridge", spec="4 per rack", confidence="confirmed")
    d("blank", "Blanking panel", "it", (0.26, 0.27, 0.29), spec="U positions inside the rack are an estimate", confidence="estimate")
    d("oob", "Management switch (SN2201)", "network", (0.48, 0.25, 0.75), bom="rack-tor-oob-switch", spec="1U, 2 per rack", confidence="reported")
    d("pshelf", "Power shelf, 33 kW", "power", (0.93, 0.55, 0.08), bom="power-shelf-33kw", spec="1U, 50 VDC out; 8 per rack, 6+2 redundant", unit_kw=33, confidence="confirmed")
    d("busbar", "Rack busbar, 1,400 A at 50 VDC", "power", (0.78, 0.47, 0.20), bom="busbar-1400a", spec="rear centre, fed from top and bottom shelf groups", confidence="confirmed")
    d("man_s", "Rack manifold, supply", "liquid", (0.15, 0.45, 0.85), shape="cyl", bom="rack-manifold", role="supply", confidence="confirmed")
    d("man_r", "Rack manifold, return", "liquid", (0.90, 0.35, 0.18), shape="cyl", bom="rack-manifold", role="return", confidence="confirmed")


def nvl72_rack(t, xc, zc, f, label, rw=0.600, rd=1.200, rh=2.294, hero=None, layout=None):
    """NVL72 rack centred at (xc, zc); f = +1 or -1 is the direction its front faces along Z.
    layout: bottom-up (kind, U) list in place of RACK_LAYOUT (e.g. VR_RACK_LAYOUT)."""
    front, rear = zc + f * rd / 2, zc - f * rd / 2
    for dx in (-rw / 2 + 0.02, rw / 2 - 0.02):
        for dz in (-rd / 2 + 0.02, rd / 2 - 0.02):
            t.box("frame", xc + dx, rh / 2, zc + dz, 0.04, rh, 0.04, group=label)
    t.box("frame", xc, rh - 0.015, zc, rw, 0.03, rd, group=label)
    t.box("frame", xc, 0.04, zc, rw, 0.08, rd, group=label)
    u = 0
    tray_zc = front - f * (TRAY_D / 2 + 0.01)
    for kind, n in (layout or RACK_LAYOUT):
        if kind == "blank":
            t.box("blank", xc, BASE + (u + n / 2) * U, front - f * 0.02, TRAY_W, n * U * 0.97, 0.02, group=label)
            u += n
            continue
        for _ in range(n):
            y = BASE + (u + 0.5) * U
            if hero and kind == "compute" and u == 30:
                hero(y, front)
            else:
                t.box(kind, xc, y, tray_zc, TRAY_W, U * 0.9, TRAY_D, group=label)
            u += 1
    t.box("busbar", xc, BASE + 26.5 * U, rear + f * 0.30, 0.07, 37 * U, 0.03, group=label)
    t.cyl("man_s", xc - rw / 2 + 0.09, BASE + 26 * U, rear + f * 0.08, 0.055, 40 * U, group=label)
    t.cyl("man_r", xc + rw / 2 - 0.09, BASE + 26 * U, rear + f * 0.22, 0.055, 40 * U, group=label)
    for k in range(4):
        t.box("cartridge", xc - 0.18 + k * 0.12, BASE + 25.5 * U, rear + f * 0.37, 0.09, 9 * U, 0.10, group=label)


# ---------------------------------------------------------------- AMD Helios rack (Open Rack Wide), used by twin #3
OU = 0.048
HELIOS_W, HELIOS_D, HELIOS_H = 1.200, 1.300, 2.300     # ORW frame, reported; total height an estimate (44 OU plus base and top)
HTRAY_W, HTRAY_D = 1.06, 0.95
# Bottom-up OU allocation. 18 compute trays, 6 switch trays and 8 power shelves; positions are an estimate.
HELIOS_LAYOUT = [("blank", 2), ("hshelf", 4), ("blank", 2), ("hcompute", 9), ("blank", 1), ("hswitch", 6), ("blank", 1),
                 ("hcompute", 9), ("blank", 2), ("hshelf", 4), ("blank", 4)]


def define_helios_types(t):
    d = t.deftype
    d("hframe", "Open Rack Wide frame (AMD Helios)", "it", (0.12, 0.10, 0.10), bom="mgx-rack-frame",
      spec="about 1,200 x 1,300 mm, 44 OU, about 2,300 kg populated (reported)", confidence="reported")
    d("hcompute", "Compute tray: 4 MI455X GPUs, 1 EPYC CPU", "it", (0.62, 0.12, 0.10), bom="tray-integration-assembly",
      spec="18 per rack, 72 GPUs (reported); liquid cooled", confidence="reported")
    d("hswitch", "Scale-up switch tray (UALink over Ethernet)", "it", (0.85, 0.55, 0.10), spec="6 per rack (reported)", confidence="reported")
    d("blank", "Blanking panel", "it", (0.26, 0.27, 0.29), spec="positions inside the rack are an estimate", confidence="estimate")
    d("hshelf", "Power shelf, 72 kW (HPR v2)", "power", (0.93, 0.55, 0.08), bom="power-shelf-33kw",
      spec="8 per rack, 6+2 (confirmed by RD121); 50 V busbar (reported)", unit_kw=72, confidence="confirmed")
    d("hbusbar", "Rack busbar, 50 V", "power", (0.78, 0.47, 0.20), spec="rear centre (reported)", confidence="reported")
    d("man_s", "Rack manifold, supply", "liquid", (0.15, 0.45, 0.85), shape="cyl", bom="rack-manifold", role="supply",
      spec="TCS supply 40 C (confirmed by RD121)", confidence="confirmed")
    d("man_r", "Rack manifold, return", "liquid", (0.90, 0.35, 0.18), shape="cyl", bom="rack-manifold", role="return",
      spec="TCS return 49.3 C (confirmed by RD121)", confidence="confirmed")


def helios_rack(t, xc, zc, f, label):
    """Helios rack centred at (xc, zc); f = +1 or -1 is the direction its front faces along Z."""
    rw, rd, rh = HELIOS_W, HELIOS_D, HELIOS_H
    front, rear = zc + f * rd / 2, zc - f * rd / 2
    for dx in (-rw / 2 + 0.025, rw / 2 - 0.025):
        for dz in (-rd / 2 + 0.025, rd / 2 - 0.025):
            t.box("hframe", xc + dx, rh / 2, zc + dz, 0.05, rh, 0.05, group=label)
    t.box("hframe", xc, rh - 0.02, zc, rw, 0.04, rd, group=label)
    t.box("hframe", xc, 0.05, zc, rw, 0.10, rd, group=label)
    u, base = 0, 0.10
    tray_zc = front - f * (HTRAY_D / 2 + 0.02)
    for kind, n in HELIOS_LAYOUT:
        if kind == "blank":
            t.box("blank", xc, base + (u + n / 2) * OU, front - f * 0.02, HTRAY_W, n * OU * 0.97, 0.02, group=label)
            u += n
            continue
        for _ in range(n):
            t.box(kind, xc, base + (u + 0.5) * OU, tray_zc, HTRAY_W, OU * 0.9, HTRAY_D, group=label)
            u += 1
    t.box("hbusbar", xc, base + 22 * OU, rear + f * 0.22, 0.10, 38 * OU, 0.04, group=label)
    t.cyl("man_s", xc - rw / 2 + 0.12, base + 22 * OU, rear + f * 0.09, 0.07, 40 * OU, group=label)
    t.cyl("man_r", xc + rw / 2 - 0.12, base + 22 * OU, rear + f * 0.09, 0.07, 40 * OU, group=label)
