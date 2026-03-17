
def create_svg(filename, content, width=1000, height=800):
    header = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" style="background-color: white;">'
    style = """
    <defs>
        <style>
            .corridor { fill: #f0f4f8; stroke: #bcccdc; stroke-width: 2; }
            .office { fill: #ffe0b2; stroke: #fb8c00; stroke-width: 2; }
            .lab { fill: #e3f2fd; stroke: #1976d2; stroke-width: 2; }
            .classroom { fill: #e8f5e9; stroke: #43a047; stroke-width: 2; }
            .amenity { fill: #f5f5f5; stroke: #757575; stroke-width: 2; }
            .entrance { fill: #c8e6c9; stroke: #2e7d32; stroke-width: 3; }
            .text-main { font-family: sans-serif; font-size: 14px; font-weight: bold; fill: #333; text-anchor: middle; dominant-baseline: middle; }
            .text-id { font-family: sans-serif; font-size: 10px; fill: #666; text-anchor: middle; }
            .focused-element { stroke: #ff0000; stroke-width: 5; filter: drop-shadow(0 0 8px rgba(255,0,0,0.5)); }
            .dimmed-element { opacity: 0.2; }
        </style>
    </defs>
    """
    footer = '</svg>'
    with open(filename, 'w') as f:
        f.write(header + style + content + footer)

# Basement Floor
basement_content = """
    <rect id="node-b-cor-main" x="450" y="100" width="100" height="600" class="corridor" />
    <rect id="node-b-ent-main" x="450" y="700" width="100" height="50" class="entrance" />
    <text x="500" y="725" class="text-main">ENTRANCE</text>
    
    <g id="room-b05">
        <rect x="150" y="100" width="300" height="100" class="lab" />
        <text x="300" y="150" class="text-main">Distribution (B/5)</text>
    </g>
    <g id="room-b03">
        <rect x="150" y="200" width="300" height="150" class="lab" />
        <text x="300" y="275" class="text-main">AutoCAD Lab (B/3)</text>
    </g>
    <g id="room-b01">
        <rect x="150" y="350" width="300" height="150" class="classroom" />
        <text x="300" y="425" class="text-main">Classroom (B/1)</text>
    </g>
    
    <g id="room-b04">
        <rect x="550" y="100" width="300" height="250" class="lab" />
        <text x="700" y="225" class="text-main">Applied Mech (B/4)</text>
    </g>
    <g id="room-b02">
        <rect x="550" y="350" width="300" height="150" class="classroom" />
        <text x="700" y="425" class="text-main">Classroom (B/2)</text>
    </g>
    
    <g id="node-b-lift">
        <rect x="450" y="50" width="50" height="50" class="amenity" />
        <text x="475" y="75" class="text-main">LIFT</text>
    </g>
    <g id="node-b-stair">
        <rect x="500" y="50" width="50" height="50" class="amenity" />
        <text x="525" y="75" class="text-main">STAIR</text>
    </g>
"""

# Ground Floor
ground_content = """
    <rect id="node-g-cor-main" x="100" y="400" width="800" height="50" class="corridor" />
    <rect id="node-g-cor-side" x="100" y="100" width="50" height="600" class="corridor" />
    
    <!-- Left Wing (Vertical) -->
    <g id="room-001"><rect x="0" y="600" width="100" height="100" class="classroom" /><text x="50" y="650" class="text-main">001</text></g>
    <g id="room-002"><rect x="0" y="500" width="100" height="100" class="classroom" /><text x="50" y="550" class="text-main">002</text></g>
    <g id="lab-003"><rect x="0" y="400" width="100" height="100" class="lab" /><text x="50" y="450" class="text-main">003</text></g>
    <g id="hod-mech-004"><rect x="0" y="300" width="100" height="100" class="office" /><text x="50" y="350" class="text-main">HOD MECH</text></g>
    <g id="faculty-005"><rect x="0" y="200" width="100" height="100" class="office" /><text x="50" y="250" class="text-main">Faculty</text></g>
    <g id="toilet-g1"><rect x="0" y="100" width="100" height="100" class="amenity" /><text x="50" y="150" class="text-main">Toilet</text></g>
    
    <!-- Top Row (Horizontal) -->
    <g id="lab-som-007"><rect x="150" y="300" width="80" height="100" class="lab" /><text x="190" y="350" class="text-main">SOM</text></g>
    <g id="store-008"><rect x="230" y="300" width="80" height="100" class="office" /><text x="270" y="350" class="text-main">Store</text></g>
    <g id="lab-phe-009"><rect x="310" y="300" width="80" height="100" class="lab" /><text x="350" y="350" class="text-main">PHE</text></g>
    <g id="lab-chem-010"><rect x="390" y="300" width="80" height="100" class="lab" /><text x="430" y="350" class="text-main">Chem</text></g>
    <g id="office-principal"><rect x="470" y="300" width="100" height="100" class="office" /><text x="520" y="350" class="text-main">Principal</text></g>
    <g id="office-main-012"><rect x="570" y="300" width="100" height="100" class="office" /><text x="620" y="350" class="text-main">Office</text></g>
    <g id="lab-ctsm-013a"><rect x="670" y="300" width="80" height="100" class="lab" /><text x="710" y="350" class="text-main">CTSM</text></g>
    
    <!-- Bottom Row (Horizontal) -->
    <g id="edp-026a"><rect x="150" y="450" width="80" height="100" class="office" /><text x="190" y="500" class="text-main">EDP</text></g>
    <g id="faculty-026b"><rect x="230" y="450" width="80" height="100" class="office" /><text x="270" y="500" class="text-main">Fac</text></g>
    <g id="lab-survey-025"><rect x="310" y="450" width="80" height="100" class="lab" /><text x="350" y="500" class="text-main">Survey</text></g>
    <g id="lab-auto-024"><rect x="390" y="450" width="80" height="100" class="lab" /><text x="430" y="500" class="text-main">Auto</text></g>
    <g id="office-student-023"><rect x="470" y="450" width="100" height="100" class="office" /><text x="520" y="500" class="text-main">Student</text></g>
    <g id="lab-sommos-022"><rect x="570" y="450" width="150" height="100" class="lab" /><text x="645" y="500" class="text-main">SOM/MOS</text></g>
    
    <!-- Right Wing -->
    <g id="room-library"><rect x="750" y="100" width="200" height="600" class="office" /><text x="850" y="400" class="text-main">Library</text></g>

    <!-- Core -->
    <g id="node-g-lift"><rect x="100" y="50" width="50" height="50" class="amenity" /><text x="125" y="75" class="text-main">LIFT</text></g>
    <g id="node-g-stair"><rect x="150" y="50" width="50" height="50" class="amenity" /><text x="175" y="75" class="text-main">STAIR</text></g>
    <g id="node-g-ent-main"><rect x="450" y="700" width="100" height="50" class="entrance" /><text x="500" y="725" class="text-main">ENTRANCE</text></g>
"""

# First Floor
first_content = """
    <rect id="node-f1-cor-main" x="100" y="400" width="800" height="50" class="corridor" />
    <rect id="node-f1-cor-side" x="100" y="100" width="50" height="600" class="corridor" />
    
    <!-- Left Wing -->
    <g id="room-101"><rect x="0" y="600" width="100" height="100" class="classroom" /><text x="50" y="650" class="text-main">101</text></g>
    <g id="room-102"><rect x="0" y="500" width="100" height="100" class="classroom" /><text x="50" y="550" class="text-main">102</text></g>
    <g id="lab-103"><rect x="0" y="400" width="100" height="100" class="lab" /><text x="50" y="450" class="text-main">103 Digital</text></g>
    <g id="lab-104"><rect x="0" y="300" width="100" height="100" class="lab" /><text x="50" y="350" class="text-main">104 Micro</text></g>
    <g id="lab-105"><rect x="0" y="200" width="100" height="100" class="lab" /><text x="50" y="250" class="text-main">105 Elec</text></g>
    
    <!-- Top Row -->
    <g id="lab-111"><rect x="150" y="300" width="80" height="100" class="lab" /><text x="190" y="350" class="text-main">111</text></g>
    <g id="lab-112"><rect x="150" y="200" width="80" height="100" class="lab" /><text x="190" y="250" class="text-main">112</text></g>
    <g id="lab-113"><rect x="230" y="300" width="80" height="100" class="lab" /><text x="270" y="350" class="text-main">113</text></g>
    <g id="lab-114"><rect x="310" y="300" width="80" height="100" class="lab" /><text x="350" y="350" class="text-main">114</text></g>
    <g id="room-115"><rect x="390" y="300" width="80" height="100" class="classroom" /><text x="430" y="350" class="text-main">115</text></g>
    <g id="room-116"><rect x="470" y="300" width="80" height="100" class="classroom" /><text x="510" y="350" class="text-main">116</text></g>
    <g id="room-117"><rect x="550" y="300" width="80" height="100" class="classroom" /><text x="590" y="350" class="text-main">117</text></g>
    <g id="room-118"><rect x="630" y="300" width="80" height="100" class="classroom" /><text x="670" y="350" class="text-main">118</text></g>
    <g id="room-109"><rect x="750" y="300" width="200" height="100" class="classroom" /><text x="850" y="350" class="text-main">109 Drawing</text></g>
    
    <!-- Bottom Row -->
    <g id="lab-124"><rect x="150" y="450" width="100" height="100" class="lab" /><text x="200" y="500" class="text-main">124</text></g>
    <g id="hod-civil-123"><rect x="250" y="450" width="100" height="100" class="office" /><text x="300" y="500" class="text-main">HOD Civil</text></g>
    <g id="room-girls-122"><rect x="350" y="450" width="100" height="100" class="amenity" /><text x="400" y="500" class="text-main">Girls CR</text></g>
    <g id="lab-121"><rect x="450" y="450" width="80" height="100" class="lab" /><text x="490" y="500" class="text-main">121</text></g>
    <g id="lab-120"><rect x="530" y="450" width="80" height="100" class="lab" /><text x="570" y="500" class="text-main">120</text></g>
    <g id="lab-126"><rect x="610" y="450" width="80" height="100" class="lab" /><text x="650" y="500" class="text-main">126</text></g>
    <g id="lab-119"><rect x="690" y="450" width="120" height="100" class="lab" /><text x="750" y="500" class="text-main">119 HW</text></g>

    <!-- Core -->
    <g id="node-f1-lift"><rect x="100" y="50" width="50" height="50" class="amenity" /><text x="125" y="75" class="text-main">LIFT</text></g>
    <g id="node-f1-stair"><rect x="150" y="50" width="50" height="50" class="amenity" /><text x="175" y="75" class="text-main">STAIR</text></g>
"""

# Second Floor
second_content = """
    <rect id="node-f2-cor-main" x="100" y="400" width="800" height="50" class="corridor" />
    <rect id="node-f2-cor-side" x="100" y="100" width="50" height="600" class="corridor" />
    
    <g id="room-201"><rect x="0" y="600" width="100" height="100" class="classroom" /><text x="50" y="650" class="text-main">201</text></g>
    <g id="lab-202"><rect x="0" y="500" width="100" height="100" class="lab" /><text x="50" y="550" class="text-main">202 Physics</text></g>
    <g id="faculty-203"><rect x="0" y="400" width="100" height="100" class="office" /><text x="50" y="450" class="text-main">Fac 203</text></g>
    
    <g id="exam-204"><rect x="150" y="300" width="100" height="100" class="office" /><text x="200" y="350" class="text-main">Exam</text></g>
    <g id="tp-205"><rect x="250" y="300" width="100" height="100" class="office" /><text x="300" y="350" class="text-main">T & P</text></g>
    <g id="faculty-206"><rect x="350" y="300" width="100" height="100" class="office" /><text x="400" y="350" class="text-main">Faculty</text></g>
    <g id="girls-207"><rect x="450" y="300" width="100" height="100" class="amenity" /><text x="500" y="350" class="text-main">Girls</text></g>
    <g id="toilet-208"><rect x="550" y="300" width="50" height="100" class="amenity" /><text x="575" y="350" class="text-main">T</text></g>
    
    <g id="comp-center-209"><rect x="650" y="100" width="150" height="150" class="lab" /><text x="725" y="175" class="text-main">Comp Center 209</text></g>
    <g id="comp-center-210"><rect x="800" y="100" width="150" height="150" class="lab" /><text x="875" y="175" class="text-main">Comp Center 210</text></g>
    
    <g id="room-211"><rect x="650" y="300" width="100" height="100" class="classroom" /><text x="700" y="350" class="text-main">211</text></g>
    <g id="room-212"><rect x="750" y="300" width="100" height="100" class="classroom" /><text x="800" y="350" class="text-main">212</text></g>
    
    <!-- Core -->
    <g id="node-f2-lift"><rect x="100" y="50" width="50" height="50" class="amenity" /><text x="125" y="75" class="text-main">LIFT</text></g>
    <g id="node-f2-stair"><rect x="150" y="50" width="50" height="50" class="amenity" /><text x="175" y="75" class="text-main">STAIR</text></g>
"""

# Third Floor
third_content = """
    <rect id="node-f3-cor-main" x="300" y="200" width="400" height="100" class="corridor" />
    
    <g id="auditorium-301">
        <rect x="300" y="300" width="600" height="400" class="lab" />
        <text x="600" y="500" class="text-main">AUDITORIUM (301)</text>
    </g>
    
    <g id="reading-302">
        <rect x="300" y="50" width="200" height="150" class="office" />
        <text x="400" y="125" class="text-main">Reading Room</text>
    </g>
    
    <g id="med-304">
        <rect x="500" y="50" width="200" height="150" class="office" />
        <text x="600" y="125" class="text-main">Medical/Counsel</text>
    </g>
    
    <!-- Core -->
    <g id="node-f3-lift"><rect x="700" y="50" width="50" height="50" class="amenity" /><text x="725" y="75" class="text-main">LIFT</text></g>
    <g id="node-f3-stair"><rect x="750" y="50" width="50" height="50" class="amenity" /><text x="775" y="75" class="text-main">STAIR</text></g>
    <g id="toilet-303"><rect x="800" y="50" width="50" height="50" class="amenity" /><text x="825" y="75" class="text-main">T</text></g>
"""

create_svg('public/maps/basement_floor.svg', basement_content)
create_svg('public/maps/ground_floor.svg', ground_content)
create_svg('public/maps/first_floor.svg', first_content)
create_svg('public/maps/second_floor.svg', second_content)
create_svg('public/maps/third_floor.svg', third_content)
