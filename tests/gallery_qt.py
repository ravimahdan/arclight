import sys
from PyQt6.QtWidgets import *; from PyQt6.QtCore import Qt
a=QApplication(sys.argv)
# Load the generated qt5ct/qt6ct colour file the way those plugins do: Fusion plus the 21 palette roles, in order.
import os, configparser; from PyQt6.QtGui import QPalette, QColor
c=configparser.ConfigParser(); c.read(os.environ['ARC_QTCT']) if 'ARC_QTCT' in os.environ else None
if c.has_section('ColorScheme'):
    a.setStyle('Fusion'); p=QPalette()
    for g,k in ((QPalette.ColorGroup.Active,'active_colors'),(QPalette.ColorGroup.Inactive,'inactive_colors'),(QPalette.ColorGroup.Disabled,'disabled_colors')):
        v=c['ColorScheme'][k].split(', '); assert len(v)==21,len(v)
        for i,x in enumerate(v): p.setColor(g,QPalette.ColorRole(i),QColor(x))
    a.setPalette(p)
w=QMainWindow(); w.setWindowTitle('Controls (Qt 6)'); w.resize(640,460); [w.menuBar().addMenu(t) for t in ('File','Edit','View')]
c=QWidget(); w.setCentralWidget(c); v=QVBoxLayout(c); h=QHBoxLayout(); v.addLayout(h)
for t in ('Normal','Default','Disabled'):
    b=QPushButton(t); b.setDefault(t=='Default'); b.setEnabled(t!='Disabled'); h.addWidget(b)
v.addWidget(QLineEdit('Editable text')); cb=QCheckBox('Checked'); cb.setChecked(True); v.addWidget(cb); r=QRadioButton('Radio'); r.setChecked(True); v.addWidget(r); x=QComboBox(); x.addItems(['One','Two']); v.addWidget(x)
s=QSlider(Qt.Orientation.Horizontal); s.setValue(50); v.addWidget(s); p=QProgressBar(); p.setValue(45); v.addWidget(p); l=QListWidget(); l.addItems(['report.odt','photo.jpg','notes.txt']); l.setCurrentRow(1); v.addWidget(l); v.addWidget(QLabel('Link: <a href="x">open</a>'))
print('style',a.style().objectName(),'platformtheme env',__import__('os').environ.get('QT_QPA_PLATFORMTHEME')); w.show(); a.exec()
