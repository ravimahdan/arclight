#!/usr/bin/env python3
"""Everything outside GTK and Cinnamon: Qt, KDE apps, terminal, VS Code, login. All from the same palette."""
import json, shutil, zipfile
from pathlib import Path
from palette import *
D = DIST; C = D / 'config'
C.mkdir(parents=True, exist_ok=True); shutil.copyfile(Path(__file__).resolve().parent.parent / 'overlay/app-icons.txt', C / 'app-icons.txt')
csv = lambda h: '%d,%d,%d' % rgb(h)
def put(p, t): p.parent.mkdir(parents=True, exist_ok=True); p.write_text(t)

def kde(name, a):
    s, st = a['s'], a['st']
    def grp(bg, alt, fg=s['text'], muted=s['muted']):
        return dict(BackgroundNormal=bg, BackgroundAlternate=alt, DecorationFocus=a['bright'], DecorationHover=a['bright'], ForegroundActive=a['bright'],
            ForegroundInactive=muted, ForegroundLink=a['bright'], ForegroundVisited=st['purple'], ForegroundNegative=st['red'],
            ForegroundNeutral=st['orange'], ForegroundNormal=fg, ForegroundPositive=st['green'])
    sec = {'Window': grp(s['window'], s['header']), 'View': grp(s['view'], mix(s['view'], s['window'], .5)), 'Button': grp(s['raised'], s['hover']),
        'Selection': grp(a['fill'], mix(a['fill'], s['window'], 0 if a['light'] else .3), s['on_fill'], s['on_fill_soft']), 'Tooltip': grp(s['header'], s['window']),
        'Complementary': grp(s['header'], s['window']), 'Header': grp(s['header'], s['window']), 'Header][Inactive': grp(s['window'], s['header'])}
    out = f'[General]\nColorScheme={name}\nName={name}\n\n[Icons]\nTheme={name}\n\n[KDE]\nwidgetStyle=Breeze\ncontrast=2\n\n[UiSettings]\nColorScheme={name}\n'
    for k, v in sec.items(): out += f'\n[Colors:{k}]\n' + ''.join(f'{x}={csv(y)}\n' for x, y in v.items())
    out += f"\n[ColorEffects:Disabled]\nColor={csv(s['window'])}\nColorAmount=0\nColorEffect=0\nContrastAmount=0.6\nContrastEffect=1\nIntensityAmount=0\nIntensityEffect=0\n"
    out += f"\n[ColorEffects:Inactive]\nEnable=false\n\n[WM]\nactiveBackground={csv(s['header'])}\nactiveForeground={csv(s['text'])}\ninactiveBackground={csv(s['window'])}\ninactiveForeground={csv(s['muted'])}\n"
    put(C / f'kde/{name}.colors', out)

def qtct(name, a):
    s, st = a['s'], a['st']
    # WindowText Button Light Midlight Dark Mid Text BrightText ButtonText Base Window Shadow Highlight HighlightedText Link LinkVisited AlternateBase NoRole ToolTipBase ToolTipText Placeholder
    bevel = ['#ffffff', s['view'], '#9fb0bc', s['line']] if a['light'] else [s['line'], s['hover'], s['edge'], s['header']]
    act = [s['text'], s['raised'], *bevel, s['text'], s['bright'], s['text'], s['view'], s['window'], '#3c4d5b' if a['light'] else '#070b10',
           a['fill'], s['on_fill'], a['bright'], st['purple'], mix(s['view'], s['window'], .5), s['window'], s['header'], s['text'], s['muted']]
    dis = list(act); dim = mix(s['window'], s['muted'], .6)
    for i in (0, 6, 8, 13, 20): dis[i] = dim
    dis[12] = s['hover']
    f = lambda l: ', '.join('#ff' + c[1:] for c in l)
    put(C / f'qtct/{name}.conf', f'[ColorScheme]\nactive_colors={f(act)}\ndisabled_colors={f(dis)}\ninactive_colors={f(act)}\n')

def vscode():
    ext = C / 'vscode/extension'; shutil.rmtree(C / 'vscode', ignore_errors=True); themes = []
    for name, a in LOOKS.items():
        s, st, on, light = a['s'], a['st'], a['s']['on_fill'], a['light']; A, F = a['bright'], a['fill']; al = lambda h, x: h + '%02x' % round(x * 255)
        ui = {'focusBorder': al(A, .6), 'foreground': s['text'], 'descriptionForeground': s['muted'], 'errorForeground': st['red'], 'icon.foreground': s['soft'],
            'selection.background': F, 'widget.shadow': '#1a273126' if light else '#00000066', 'textLink.foreground': A, 'textLink.activeForeground': A,
            'button.background': F, 'button.foreground': on, 'button.hoverBackground': mix(F, A, .18), 'button.secondaryBackground': s['raised'], 'button.secondaryForeground': s['text'],
            'checkbox.background': s['view'], 'checkbox.border': s['line'], 'dropdown.background': s['raised'], 'dropdown.border': s['line'], 'input.background': s['view'], 'input.border': s['line'],
            'input.foreground': s['text'], 'input.placeholderForeground': s['muted'], 'inputOption.activeBackground': al(A, .2), 'inputOption.activeBorder': A,
            'badge.background': F, 'badge.foreground': on, 'progressBar.background': A, 'scrollbar.shadow': '#1a27311f' if light else '#00000044',
            'scrollbarSlider.background': al(s['muted'], .28), 'scrollbarSlider.hoverBackground': al(s['muted'], .45), 'scrollbarSlider.activeBackground': al(A, .5),
            'list.activeSelectionBackground': F, 'list.activeSelectionForeground': on, 'list.focusHighlightForeground': on, 'list.inactiveSelectionBackground': s['raised'], 'list.hoverBackground': al(A, .09), 'list.highlightForeground': A, 'list.focusOutline': al(A, .5),
            'activityBar.background': s['header'], 'activityBar.foreground': A, 'activityBar.inactiveForeground': s['muted'], 'activityBar.activeBorder': A, 'activityBar.border': s['edge'], 'activityBarBadge.background': F, 'activityBarBadge.foreground': on,
            'sideBar.background': s['window'], 'sideBar.foreground': s['soft'], 'sideBar.border': s['edge'], 'sideBarTitle.foreground': s['text'], 'sideBarSectionHeader.background': s['header'],
            'editorGroupHeader.tabsBackground': s['header'], 'editorGroup.border': s['edge'], 'tab.activeBackground': s['window'], 'tab.activeForeground': s['bright'], 'tab.activeBorderTop': A, 'tab.inactiveBackground': s['header'], 'tab.inactiveForeground': s['muted'], 'tab.border': s['edge'], 'tab.hoverBackground': s['window'],
            'editor.background': s['window'], 'editor.foreground': s['text'], 'editorLineNumber.foreground': s['numbers'], 'editorLineNumber.activeForeground': A, 'editorCursor.foreground': A,
            'editor.selectionBackground': al(F, .26 if light else .75), 'editor.inactiveSelectionBackground': al(F, .15 if light else .4), 'editor.lineHighlightBackground': s['view'], 'editor.wordHighlightBackground': al(A, .14), 'editor.findMatchBackground': al(st['orange'], .45), 'editor.findMatchHighlightBackground': al(st['orange'], .22),
            'editorIndentGuide.background1': s['raised'], 'editorIndentGuide.activeBackground1': s['line'], 'editorBracketMatch.background': al(A, .15), 'editorBracketMatch.border': al(A, .5), 'editorWidget.background': s['header'], 'editorWidget.border': al(A, .28), 'editorHoverWidget.background': s['header'], 'editorHoverWidget.border': al(A, .28), 'editorSuggestWidget.background': s['header'], 'editorSuggestWidget.selectedBackground': F, 'editorSuggestWidget.selectedForeground': on, 'editorSuggestWidget.focusHighlightForeground': on,
            'editorError.foreground': st['red'], 'editorWarning.foreground': st['orange'], 'editorInfo.foreground': st['blue'], 'editorGutter.addedBackground': st['green'], 'editorGutter.modifiedBackground': st['blue'], 'editorGutter.deletedBackground': st['red'], 'diffEditor.insertedTextBackground': al(st['green'], .14), 'diffEditor.removedTextBackground': al(st['red'], .15),
            'titleBar.activeBackground': s['header'], 'titleBar.activeForeground': s['text'], 'titleBar.inactiveBackground': s['window'], 'titleBar.inactiveForeground': s['muted'], 'titleBar.border': al(A, .28), 'menu.background': s['header'], 'menu.foreground': s['text'], 'menu.selectionBackground': F, 'menu.selectionForeground': on, 'menu.border': al(A, .28),
            'statusBar.background': s['header'], 'statusBar.foreground': s['soft'], 'statusBar.border': al(A, .28), 'statusBar.noFolderBackground': s['header'], 'statusBar.debuggingBackground': a['area']['orange'], 'statusBar.debuggingForeground': on, 'statusBarItem.remoteBackground': F, 'statusBarItem.remoteForeground': on,
            'panel.background': s['header'], 'panel.border': s['edge'], 'panelTitle.activeBorder': A, 'panelTitle.activeForeground': s['bright'], 'panelTitle.inactiveForeground': s['muted'], 'quickInput.background': s['header'], 'quickInputList.focusBackground': F, 'quickInputList.focusForeground': on, 'notifications.background': s['header'], 'notifications.border': al(A, .28), 'peekView.border': A, 'peekViewEditor.background': s['header'], 'peekViewResult.background': s['header'],
            'terminal.background': s['term'], 'terminal.foreground': s['text'], 'terminalCursor.foreground': A}
        for i, n in enumerate('Black Red Green Yellow Blue Magenta Cyan White'.split()): ui[f'terminal.ansi{n}'], ui[f'terminal.ansiBright{n}'] = a['ansi'][i], a['ansi'][i + 8]
        tok = lambda sc, c, fs=None: {'scope': sc, 'settings': {'foreground': c, **({'fontStyle': fs} if fs else {})}}
        toks = [tok(['comment', 'punctuation.definition.comment'], s['comment'], 'italic'), tok(['string', 'constant.other.symbol'], st['green']), tok(['constant.numeric', 'constant.language', 'constant.character'], st['orange']),
            tok(['keyword', 'storage', 'keyword.control'], st['purple']), tok(['keyword.operator', 'punctuation'], s['soft']), tok(['entity.name.function', 'support.function'], st['blue']),
            tok(['entity.name.type', 'entity.name.class', 'support.type', 'support.class'], st['yellow']), tok(['variable', 'meta.definition.variable'], s['text']), tok(['variable.parameter'], s['param']), tok(['variable.language', 'entity.name.tag'], st['red']),
            tok(['entity.other.attribute-name', 'support.type.property-name', 'variable.other.property'], s['prop']), tok(['markup.heading', 'entity.name.section'], A, 'bold'), tok(['markup.bold'], s['bright'], 'bold'), tok(['markup.italic'], s['text'], 'italic'), tok(['markup.inline.raw'], st['green']), tok(['invalid'], st['red'])]
        label = a['title']
        put(ext / f'themes/{name}.json', json.dumps({'name': label, 'type': 'light' if light else 'dark', 'semanticHighlighting': True, 'colors': ui, 'tokenColors': toks}, indent=1))
        themes.append({'label': label, 'uiTheme': 'vs' if light else 'vs-dark', 'path': f'./themes/{name}.json'})
    put(ext / 'package.json', json.dumps({'name': 'arclight', 'displayName': 'Arclight', 'publisher': 'local', 'version': '1.1.0', 'description': 'Matches the Arclight desktop theme', 'license': 'GPL-3.0-or-later',
        'engines': {'vscode': '^1.75.0'}, 'categories': ['Themes'], 'contributes': {'themes': themes}}, indent=1))
    with zipfile.ZipFile(C / 'vscode/arclight.vsix', 'w', zipfile.ZIP_DEFLATED) as z:
        def add(n, text):                                 # fixed date, so the same palette always gives the same file
            z.writestr(zipfile.ZipInfo(n, (2026, 1, 1, 0, 0, 0)), text, zipfile.ZIP_DEFLATED)
        add('[Content_Types].xml', '<?xml version="1.0" encoding="utf-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="json" ContentType="application/json"/><Default Extension="vsixmanifest" ContentType="text/xml"/></Types>')
        add('extension.vsixmanifest', '<?xml version="1.0" encoding="utf-8"?><PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011"><Metadata><Identity Language="en-US" Id="arclight" Version="1.1.0" Publisher="local"/><DisplayName>Arclight</DisplayName><Description>Matches the Arclight desktop theme</Description><Categories>Themes</Categories><Properties><Property Id="Microsoft.VisualStudio.Code.Engine" Value="^1.75.0"/></Properties></Metadata><Installation><InstallationTarget Id="Microsoft.VisualStudio.Code"/></Installation><Dependencies/><Assets><Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true"/></Assets></PackageManifest>')
        for p in sorted(ext.rglob('*')):
            if p.is_file(): add('extension/' + str(p.relative_to(ext)), p.read_text())

for n, a in LOOKS.items(): kde(n, a); qtct(n, a)
vscode()
put(C / 'terminal.json', json.dumps({n: dict(background=a['s']['term'], foreground=a['s']['text'], cursor=a['bright'], palette=a['ansi']) for n, a in LOOKS.items()}, indent=1))
print('configs built')
