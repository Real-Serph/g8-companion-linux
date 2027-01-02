import os
import sys
app_id=os.environ.get('FLATPAK_ID','de.g8.Companion')
sys.argv[0]=app_id
import gi, json, subprocess, urllib.request, copy
from pathlib import Path
gi.require_version('Gtk','3.0')
from gi.repository import Gtk as G, GLib
GLib.set_prgname(app_id)
GLib.set_application_name('G8 Companion')
root=Path(__file__).resolve().parent
proc=subprocess.Popen([root/'backend','--no-open'],stdout=subprocess.PIPE,text=True)
base,key=proc.stdout.readline().split()[-1].split('/#')
def api(route,data=None):
    req=urllib.request.Request(base+'/'+route,json.dumps(data).encode(),{'Origin':base,'X-G8-Key':key,'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=12) as result:
        response=json.load(result)
    if 'failure' in response: raise RuntimeError(response['failure'])
    return response['data']
config=api('load') or {}
language=config.get('privateContent',{}).get('language','de')
translations=json.loads((root/'en.json').read_text(encoding='utf-8')) if language=='en' else {}
def tr(message):
    return translations.get(message,message)

model=config.setdefault('modelContent',{})
model['app']='G8-1'
saved=model.setdefault('saved',[])
neutral=dict(mode='normal',enabled=[False]*5,amount=[12,50,50,0,0],bands=[0]*10,eq=False)
onboard=copy.deepcopy(neutral)
onboard['enabled'][1]=True
presets={'Neutral':[0]*10,'Bass':[4,4,3,1,0,0,0,0,0,0],'Sprache':[-4,-3,-2,-1,0,2,3,2,0,-1],'Film':[3,3,1,0,-1,1,2,1,0,0],'FPS · Schritte':[-4,-3,-2,-1,1,2,3,2,-1,-2],'Musik':[2,2,1,0,0,1,1,0,1,1],'Sanfte Höhen':[1,1,0,0,0,0,-1,-2,-4,-3]}
from gi.repository import Gio
application=G.Application(application_id=app_id,flags=Gio.ApplicationFlags.NON_UNIQUE)
application.register(None)
w=G.ApplicationWindow(application=application,title='G8 Companion')
w.set_show_menubar(False)
w.set_icon_from_file(str(root/'g8-companion.svg'))
w.set_default_size(1080,685)
w.connect('destroy',G.main_quit)
def box(parent,vertical=False,expand=False):
    b=G.Box(orientation=G.Orientation.VERTICAL if vertical else G.Orientation.HORIZONTAL,spacing=12)
    parent.pack_start(b,expand,expand,0)
    return b
def add(parent,item,expand=False):
    parent.pack_start(item,expand,expand,0)
    return item
from gi.repository import GObject
class Choice(G.MenuButton):
    __gsignals__={'changed':(GObject.SignalFlags.RUN_FIRST,None,())}
    def __init__(self):
        super().__init__()
        self.values=[]
        self.captions=[]
        self.index=-1
        self.popup_panel=G.Popover.new(self)
        self.set_popover(self.popup_panel)
        scroll=G.ScrolledWindow()
        scroll.set_policy(G.PolicyType.NEVER,G.PolicyType.AUTOMATIC)
        scroll.set_propagate_natural_height(True)
        scroll.set_max_content_height(296)
        self.options=G.Box(orientation=G.Orientation.VERTICAL,margin=5,spacing=2)
        scroll.add(self.options)
        self.popup_panel.add(scroll)
        scroll.show_all()
    def append_text(self,text,caption=None):
        idx=len(self.values)
        self.values.append(text)
        self.captions.append(text if caption is None else caption)
        opt=add(self.options,G.Button(label=self.captions[-1]))
        opt.get_child().set_xalign(0)
        opt.connect('clicked',lambda *_:self.pick(idx))
        opt.show_all()
    def pick(self,index):
        self.popup_panel.popdown()
        self.set_active(index)
    def remove_all(self):
        for child in self.options.get_children():child.destroy()
        self.values=[]
        self.captions=[]
        self.index=-1
    def get_active(self):return self.index
    def get_active_text(self):return self.values[self.index] if self.index>=0 else None
    def set_active(self,n):
        if self.index==n:return
        self.index=n
        self.set_label((self.captions[n] if n>=0 else '')+'   ▾')
        for i,b in enumerate(self.options.get_children()):
            b.set_label(('✓  ' if i==n else '     ')+self.captions[i])
        self.emit('changed')
def combo(parent,items):
    c=add(parent,Choice())
    for item in items:c.append_text(item)
    return c
def scale(parent,lo,hi,vertical=False):
    s=add(parent,G.Scale.new_with_range(G.Orientation.VERTICAL if vertical else G.Orientation.HORIZONTAL,lo,hi,1),True)
    s.set_digits(0)
    s.set_inverted(vertical)
    return s
from gi.repository import Gdk
G.Window.set_default_icon_from_file(str(root/'g8-companion.svg'))
w.set_wmclass(app_id,app_id)
style=G.CssProvider()
style.load_from_data(b"""
dialog, messagedialog, dialog.background, dialog box, dialog .dialog-vbox, dialog .dialog-action-area, dialog headerbar, dialog headerbar:backdrop, dialog headerbar box {background:#191b21;color:#f6f7fb;box-shadow:none;}
dialog label, dialog headerbar label, dialog headerbar button label, dialog button label {color:#f6f7fb;}
dialog entry {background:#262930;color:#fafbff;caret-color:#ff813c;border:1px solid #525764;}
dialog entry:focus {border-color:#ff813c;}
dialog entry selection {background:#ff813c;color:#131419;}
dialog button.suggested-action label {color:#16171a;}
dialog button {padding:7px 14px;}

.route:checked, .route:checked label, .route:checked image {background:#ff813c;color:#16171a;}
.route {border-radius:16px;padding:7px 3px;}
.profile {background:transparent;border:0;padding:3px;}
.chosen {border-color:#ff813c;}
popover, popover.background {background:#22242a;color:white;}

.side {background:#18191f;padding:12px;}
.side button {border:none;background:transparent;padding:10px 12px;}
.side button:hover {background:#282b32;}
.side button.current {background:#39251e;color:#ff893f;font-weight:bold;}
menu arrow, menu scrollbutton, .gtkstyle-fallback {background:#22242b;color:#ff823e;}
window, notebook, stack {background:#111216;color:#fafafa;border:none;}
header, notebook header {background:#17181c;border:none;}
notebook tab {padding:12px 18px;color:#b9becb;font-weight:bold;}
notebook tab:checked {color:#ff813c;box-shadow:inset 0 -3px #ff813c;}
button, entry {background:#25272e;color:#fafafa;border:1px solid #34363f;border-radius:8px;box-shadow:none;text-shadow:none;}
button:hover {background:#363842;}
button.suggested-action,button.toggle:checked {background:#ff813c;color:#15161a;font-weight:bold;}
scale trough {background:#3a3c45;min-height:5px;min-width:5px;}
scale highlight,switch:checked {background:#ff813c;}
scale slider {background:#ff813c;min-width:15px;min-height:15px;border:none;box-shadow:none;}
scale:disabled slider,scale:disabled highlight {background:#696d78;}
switch {background:#44464f;border-radius:16px;min-width:40px;}
switch slider {background:white;border-radius:50%;}
.card {background:#1d1f24;border:1px solid #2d3037;border-radius:15px;padding:16px;}
.hero {background:linear-gradient(to right,#1e1f24,#202126);}
headerbar {background:#17181c;color:white;border:0;box-shadow:none;min-height:32px;}
menu, menuitem, menuitem label, menuitem cellview, menuitem * {background-color:#22242b;color:#fafafa;}
menuitem {padding:8px 14px;}
menuitem:hover, menuitem:hover * {background-color:#ff813c;color:#15161a;}
headerbar button {padding:2px;min-height:20px;background:transparent;border:none;}
switch slider {min-width:16px;min-height:16px;margin:3px;}
switch {min-width:36px;font-size:0;}
.source:checked {background:#ff813c;color:#17181c;}
.source:checked label {color:#17181c;font-weight:bold;}
.source {padding:10px;}
levelbar block.filled {background:#ff813c;border:none;}
levelbar block.empty {background:#3a3d45;border:none;}
levelbar block {min-height:9px;}
scale slider {min-width:13px;min-height:13px;}

""")
G.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(),style,800)
def card(parent,expand=False):
    b=box(parent,True,expand)
    b.get_style_context().add_class('card')
    return b
def heading(parent,title):
    label=add(parent,G.Label(xalign=0),True)
    label.set_markup('<b><big>'+title+'</big></b>')
    return label
layout=G.Box(orientation=G.Orientation.VERTICAL,spacing=0)
w.add(layout)
shell=box(layout,expand=True)
shell.set_spacing(0)
sidebar=box(shell,True)
sidebar.set_size_request(185,-1)
sidebar.get_style_context().add_class('side')
tabs=add(shell,G.Notebook(),True)
brand=G.Box(spacing=10,margin=6)
from gi.repository import GdkPixbuf
add(brand,G.Image.new_from_pixbuf(GdkPixbuf.Pixbuf.new_from_file_at_size(str(root/'g8-companion.svg'),32,32)))
heading(brand,'G8 Companion')
brand.show_all()
def page(name):
    p=G.Box(orientation=G.Orientation.VERTICAL,spacing=10,margin=14)
    viewport=G.ScrolledWindow()
    viewport.set_policy(G.PolicyType.AUTOMATIC,G.PolicyType.AUTOMATIC)
    viewport.add(p)
    tabs.append_page(viewport,G.Label(label=name))
    return p
main=page(tr('Übersicht'))
main.set_margin_top(0)
hero=add(main,G.Overlay())

art=G.DrawingArea()
art.set_size_request(-1,152)
hero.add(art)
def banner(widget,ctx):
    width=widget.get_allocated_width()
    height=widget.get_allocated_height()
    ctx.set_source_rgb(.117,.12,.14)
    ctx.paint()
    ratio=min(height/197,width/760)
    offset=width-691*ratio
    ctx.save()
    ctx.translate(offset,(height-197*ratio)/2)
    ctx.scale(ratio,ratio)
    import math
    for i in range(32):
        ctx.set_source_rgba(1,.42,.12,.17+.18*i/32)
        ctx.set_line_width(1.25)
        ctx.move_to(0,130)
        ctx.curve_to(250,138,368,15+i*4,450,98)
        ctx.curve_to(533,183-i*4,588,-36+i*7,691,56+i*3)
        ctx.stroke()
    ctx.restore()
art.connect('draw',banner)
info=G.Box(orientation=G.Orientation.VERTICAL,spacing=9,halign=G.Align.START)
info.get_style_context().add_class('bannertext')
hero.add_overlay(info)
info.set_margin_start(20)
info.set_valign(G.Align.CENTER)
status=add(info,G.Label(label=tr('Verbinde …'),xalign=0))
title_row=box(info)
title_row.set_spacing(8)
add(title_row,G.Label(xalign=0)).set_markup('<span size="18000" weight="bold">Sound Blaster G8</span>')
# Draw the companion mark beside the device name.
def draw_mark(widget,ctx):
    import cairo
    ctx.scale(widget.get_allocated_width()/128,widget.get_allocated_height()/128)
    ctx.set_source_rgb(1,.51,.24)
    ctx.set_line_width(8)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i,height in enumerate((14,30,54,76,52,26,10)):
        x=19+i*15
        ctx.move_to(x,64+height/2)
        ctx.rel_line_to(height*.18,-height)
        ctx.stroke()
mark=add(title_row,G.DrawingArea())
mark.set_size_request(35,35)
mark.set_valign(G.Align.CENTER)
mark.connect('draw',draw_mark)
body=box(main,expand=True)
left=card(body,True)
row=box(left)
heading(row,'Acoustic Engine')
mode=combo(row,['Normal','Direct Mode','Scout Mode'])
modes=['normal','direct','scout']
fx=box(left,True,True)
effects=[]
for name in ['Surround','Crystalizer','Bass','Smart Volume','Dialog+']:
    row=box(fx,expand=True)
    label=add(row,G.Label(label=name,xalign=0))
    label.set_size_request(107,-1)
    slider=scale(row,0,100)
    slider.set_value_pos(G.PositionType.RIGHT)
    check=add(row,G.Switch(valign=G.Align.CENTER))
    effects.append((check,slider))
right=box(body,True)
right.set_valign(G.Align.CENTER)
right.set_size_request(264,-1)
audio=card(sidebar)
row=box(audio)
add(row,G.Label(label=tr('Pegel')))
mute=add(row,G.ToggleButton(label=tr('Stumm')))
volume=scale(audio,0,100)
volume.set_value_pos(G.PositionType.RIGHT)
quick=card(right)
quick.set_spacing(12)
def shortcut(name,desc):
    if quick.get_children():add(quick,G.Separator())
    row=box(quick)
    row.set_valign(G.Align.CENTER)
    text=box(row,True,True)
    text.set_valign(G.Align.CENTER)
    text.set_spacing(3)
    add(text,G.Label(xalign=0)).set_markup("<b>"+name+"</b>")
    add(text,G.Label(xalign=0)).set_markup('<small>'+desc+'</small>')
    return add(row,G.Switch(valign=G.Align.CENTER))
quick_eq=shortcut('Equalizer',tr('10 Frequenzbänder'))
direct=shortcut('Direct Mode',tr('Signal ohne Effekte'))
scout=shortcut('Scout Mode',tr('Schritte hervorheben'))
last_command=None

def device_action(name, operation, result='Bestätigt'):
    global last_command
    try:
        value=operation()
    except Exception:
        last_command=(name,'Fehlgeschlagen')
        raise
    last_command=(name,result)
    return value

def output_report(choice=None):
    if choice not in (None,2,4):raise ValueError(tr('Ausgang ungültig'))
    payload=bytes([90,44,1,1]) if choice is None else bytes([90,44,5,0,choice])
    fd=os.open(device_node(),os.O_RDWR|os.O_NONBLOCK)
    try:
        if os.write(fd,b'\0'+payload.ljust(64,b'\0'))!=65:return None
        deadline=time.monotonic()+.25
        while time.monotonic()<deadline and select.select([fd],[],[],max(0,deadline-time.monotonic()))[0]:
            data=os.read(fd,64)
            if not data:break
            if len(data)>=5 and data[:4]==bytes([90,44,5,1]) and data[4] in (2,4):return data[4]
    finally:os.close(fd)
    return None
def display_route(value):
    for code,btn in routes.items():
        btn.handler_block(btn.route_id)
        btn.set_active(value==code)
        btn.handler_unblock(btn.route_id)
    led.set_text({2:tr('○  LED aus'),4:tr('●  LED leuchtet weiß')}.get(value,tr('Status unbekannt')))
def select_route(btn,code):
    global last_command
    if not btn.get_active():
        display_route(code)
        return
    try:
        actual=device_action('Audioausgang',lambda:output_report(code))
        if actual!=code:last_command=('Audioausgang','Keine Bestätigung der G8')
        display_route(actual)
        if actual!=code:notice.set_text(tr('Ausgang nicht bestätigt'))
    except Exception as exc:
        display_route(None)
        notice.set_text(tr(str(exc)))
def read_route():
    try:display_route(output_report())
    except (OSError,RuntimeError):display_route(None)
    return True
add(quick,G.Separator())
heading(box(quick),tr('Audioausgang'))
routes={}
routebar=box(quick)
routebar.set_spacing(2)
routebar.set_homogeneous(True)
for code,title,icon in [(2,'Speaker','audio-speakers-symbolic'),(4,'Headphone','audio-headphones-symbolic')]:
    btn=add(routebar,G.ToggleButton(),True)
    inner=G.Box(spacing=4,halign=G.Align.CENTER)
    btn.add(inner)
    add(inner,G.Image.new_from_icon_name(icon,G.IconSize.MENU))
    add(inner,G.Label(label=title))
    btn.get_style_context().add_class('route')
    btn.route_id=btn.connect('toggled',select_route,code)
    routes[code]=btn
led=add(quick,G.Label(xalign=0))

eq=page('Equalizer')
row=box(eq)
enable=add(row,G.CheckButton(label=tr('Equalizer aktiv')))
custom=config.setdefault('privateContent',{}).setdefault('eq_saved',{})
preset=add(row,Choice())
def fill_presets():
    for key in ['Individuell',*presets]:
        preset.append_text(key,tr(key))
    for key in custom:
        preset.append_text(key)
fill_presets()
eqname=add(row,G.Entry(placeholder_text=tr('EQ-Name'),max_length=24))
eqname.set_width_chars(12)
curve=add(eq,G.DrawingArea())
curve.set_size_request(-1,156)
def draw_curve(widget,ctx):
    import cairo
    from math import pi
    width,height=widget.get_allocated_width(),widget.get_allocated_height()
    dark=colors.get_active()==1 or (colors.get_active()==0 and prefer_dark)
    bg=(.105,.113,.132) if dark else (.985,.985,.99)
    ink=(.78,.80,.85) if dark else (.24,.27,.32)
    accent=(1,.50,.23) if dark else (.78,.29,.035)
    ctx.save()
    for x,y,a in ((width-11,11,-pi/2),(width-11,height-11,0),(11,height-11,pi/2),(11,11,pi)):
        ctx.arc(x,y,10,a,a+pi/2)
    ctx.close_path()
    ctx.set_source_rgb(*bg)
    ctx.fill_preserve()
    ctx.clip()
    mid=height/2
    unit=(height-30)/24
    gap=columns.get_spacing()
    step=(width+gap)/len(bands)
    pts=[((i+.5)*step-gap/2, mid-slider.get_value()*unit) for i,slider in enumerate(bands)]
    ctx.set_font_size(10)
    for db in (-12,-6,0,6,12):
        y=mid-db*unit
        ctx.set_source_rgba(*ink,.36 if db==0 else .13)
        ctx.set_line_width(1)
        ctx.move_to(32,y+.5);ctx.line_to(width-11,y+.5);ctx.stroke()
        ctx.set_source_rgba(*ink,.86)
        ctx.move_to(9,y+3);ctx.show_text(f'{db:+d}' if db else '0')
    for x,y in pts:
        ctx.set_source_rgba(*ink,.09)
        ctx.move_to(x,14);ctx.line_to(x,height-14);ctx.stroke()
    ctx.move_to(*pts[0])
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        dx=(x1-x0)*.39
        ctx.curve_to(x0+dx,y0,x1-dx,y1,x1,y1)
    path=ctx.copy_path()
    ctx.line_to(pts[-1][0],mid);ctx.line_to(pts[0][0],mid);ctx.close_path()
    fill=cairo.LinearGradient(0,14,0,height-14)
    for position,alpha in ((0,.34),(.5,.055),(1,.29)):
        fill.add_color_stop_rgba(position,*accent,alpha)
    ctx.set_source(fill);ctx.fill()
    ctx.append_path(path);ctx.set_source_rgb(*accent);ctx.set_line_width(2.6);ctx.stroke()
    for x,y in pts:
        ctx.arc(x,y,3.8,0,2*pi)
        ctx.set_source_rgb(*bg);ctx.fill_preserve()
        ctx.set_source_rgb(*accent);ctx.set_line_width(1.7);ctx.stroke()
    ctx.restore()
curve.connect('draw',draw_curve)
bands=[]
columns=box(eq,expand=True)
columns.set_homogeneous(True)
for hz in '31 62 125 250 500 1k 2k 4k 8k 16k'.split():
    column=box(columns,True,True)
    bands.append(scale(column,-12,12,True))
    add(column,G.Label(label=hz))
add(eq,G.Label(label=tr('Frequenz in Hz · Pegel in dB')))
profiles=page(tr('Profile'))
create=card(profiles)
row=box(create)
heading(row,tr('Klangprofile'))
listing=box(profiles,True)
settings=page(tr('Einstellungen'))
prefs=card(settings)
private=config.setdefault('privateContent',{})
private.setdefault('eq_saved',{})
def setting(title):
    line=box(prefs)
    line.set_size_request(-1,43)
    add(line,G.Label(label=title,xalign=0),True)
    return line
language_row=setting(tr('App-Sprache'))
language_choice=combo(language_row,['Deutsch','English'])
language_choice.set_active(1 if language=='en' else 0)
restart=add(language_row,G.Button(label='Restart app' if language=='en' else 'App neu starten'))
restart.set_no_show_all(True)
def choose_language(widget):
    selected=('de','en')[widget.get_active()]
    previous=private.get('language',language)
    private['language']=selected
    try:
        api('save',config)
    except Exception as exc:
        private['language']=previous
        widget.handler_block(language_handler)
        widget.set_active(1 if previous=='en' else 0)
        widget.handler_unblock(language_handler)
        notice.set_text(tr(str(exc)))
        return
    restart.set_label('Restart app' if selected=='en' else 'App neu starten')
    restart.set_visible(selected!=language)
    notice.set_text(('English will be used at the next start.' if selected=='en' else 'Deutsch wird beim nächsten Start verwendet.') if selected!=language else '')
language_handler=language_choice.connect('changed',choose_language)
restart_requested=False
def restart_app(*args):
    global restart_requested
    restart_requested=True
    G.main_quit()
restart.connect('clicked',restart_app)
colors=combo(setting(tr('Darstellung')),['System',tr('Dunkel'),tr('Hell')])
themes=['auto','dark','light']
colors.set_active(themes.index(private.get('theme','auto')))
compact=add(setting(tr('Kompakte Geräteansicht')),G.Switch(valign=G.Align.CENTER))
compact.set_active(private.get('compact',False))
formats=add(setting(tr('Audioformat anzeigen')),G.Switch(valign=G.Align.CENTER))
formats.set_active(private.get('format',True))
def appearance(*args):
    global prefer_dark
    if colors.get_active()==0:prefer_dark=system_dark()
    private.update(theme=themes[colors.get_active()],compact=compact.get_active(),format=formats.get_active())
    hero.set_visible(not compact.get_active())
    signal.set_visible(formats.get_active())
    if colors.get_active()==2 or (colors.get_active()==0 and not prefer_dark):
        light.load_from_data(b"""
window, notebook, stack, notebook header, headerbar, headerbar:backdrop, .side, .side button, .hero, dialog, messagedialog, dialog.background, dialog box, dialog headerbar, dialog headerbar box, dialog headerbar:backdrop {background:#f1f3f7;color:#232735;}
label, notebook tab, dialog label, dialog button label, dialog headerbar label, dialog headerbar button label {color:#212531;}
.card, popover, popover.background, button, entry, dialog entry {background:#ffffff;color:#20232b;border-color:#d6dae2;}
.side {border-right:1px solid #dfe2e9;}
.side button:hover, button:hover {background:#e5e9f1;}
.side button.current, .side button.current label {background:#ffe5d4;color:#9e3700;}
.hero, .hero label, .bannertext label {color:#ffffff;}
.hero {background:#1e1f24;}
button:checked, button:checked label, button.suggested-action, button.suggested-action label, dialog button.suggested-action label, entry selection {background:#ff813c;color:#17181b;}
scale trough {background:#d6d9e1;border:0;}
scale:disabled slider,scale:disabled highlight {background:#959dab;}
switch {background:#adb4c1;border:0;}
switch:checked {background:#ff813c;}
switch slider {background:#ffffff;}
separator {background:#dfe3eb;}
entry:focus, dialog entry:focus {border-color:#c84a00;}
.profile {background:transparent;}
""")
    else:light.load_from_data(b'')
light=G.CssProvider()
def kde_dark():
    import configparser
    path=Path(os.environ.get('XDG_CONFIG_HOME') or Path.home()/'.config')/'kdeglobals'
    cfg=configparser.RawConfigParser(strict=False)
    try:
        cfg.read(path,encoding='utf-8')
        rgb=[int(v) for v in cfg.get('Colors:Window','BackgroundNormal').split(',')[:3]]
        if len(rgb)==3:return sum(x*y for x,y in zip(rgb,(.2126,.7152,.0722)))<128
    except (OSError,ValueError,configparser.Error):pass
    return None

def system_dark():
    if 'KDE' in os.environ.get('XDG_CURRENT_DESKTOP','').upper():
        kde=kde_dark()
        if kde is not None:return kde
    try:
        bus=Gio.bus_get_sync(Gio.BusType.SESSION,None)
        val=bus.call_sync('org.freedesktop.portal.Desktop','/org/freedesktop/portal/desktop','org.freedesktop.portal.Settings','Read',GLib.Variant('(ss)',('org.freedesktop.appearance','color-scheme')),None,Gio.DBusCallFlags.NONE,800,None).unpack()[0]
        if val in (1,2):return val==1
    except GLib.Error:pass
    return G.Settings.get_default().get_property('gtk-application-prefer-dark-theme')
prefer_dark=system_dark()
def watch_theme():
    global prefer_dark
    if colors.get_active()==0:
        dark=system_dark()
        if dark!=prefer_dark:
            prefer_dark=dark
            appearance()
    return True
GLib.timeout_add_seconds(2,watch_theme)
G.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(),light,900)
colors.connect('changed',appearance)
for toggle in (compact,formats):toggle.connect('notify::active',appearance)
# G8 HID reports: Xardas78/Sound-Blaster-G8-Control, protocol.rs
# and scandinave/blaster-g8, docs/protocol.md
import select,time
def device_node():
    nodes=[]
    for node in Path('/sys/class/hidraw').glob('hidraw*'):
        interface=(node/'device').resolve().parent
        usb=interface.parent
        try:
            if (interface/'bInterfaceNumber').read_text().strip()=='04' and (usb/'idVendor').read_text().strip().lower()=='041e' and (usb/'idProduct').read_text().strip().lower()=='329b':
                nodes.append(Path('/dev')/node.name)
        except OSError:continue
    if len(nodes)!=1:raise RuntimeError(tr('G8 an USB-1 nicht eindeutig erkannt'))
    return nodes[0]
def read_direct():
    fd=os.open(device_node(),os.O_RDWR|os.O_NONBLOCK)
    try:
        if os.write(fd,bytes.fromhex('00 5a 39 05 01 20 00 00 00').ljust(65,b'\0'))!=65:return None
        deadline=time.monotonic()+.35
        while select.select([fd],[],[],max(0,deadline-time.monotonic()))[0]:
            data=os.read(fd,64)
            if not data:return None
            if len(data)>=5 and data.startswith(b'\x5a\x39') and data[3]==1:return bool(data[4]&32)
            if time.monotonic()>=deadline:break
    finally:os.close(fd)
    return None

def report(payload):
    decoder_frames=[bytes.fromhex('5a1207019702'+v) for v in ('00000040','0000803f','00004040')]
    if payload not in decoder_frames+[bytes.fromhex('5a9b0103')]+[bytes([90,57,3,0,k,v]) for k in (14,28) for v in (0,1)]:
        raise ValueError(tr('Unbekannter Gerätebefehl'))
    fd=os.open(device_node(),os.O_RDWR|os.O_NONBLOCK)
    try:
        if os.write(fd,b'\0'+payload.ljust(64,b'\0'))!=65:raise RuntimeError(tr('USB-Schreibfehler'))
        if payload[1]==155:return
        deadline=time.monotonic()+1
        while time.monotonic()<deadline:
            if not select.select([fd],[],[],max(0,deadline-time.monotonic()))[0]:break
            reply=os.read(fd,64)
            if not reply:break
            if payload in decoder_frames:
                if reply.startswith(bytes.fromhex('5a020a1200')):return
                if reply.startswith(bytes.fromhex('5a92')):raise RuntimeError(tr('Decoder-Befehl abgelehnt'))
                continue
            if reply.startswith(bytes([90,2,10,57,0])+payload[4:]):return
            if reply.startswith(bytes([90,185])):raise RuntimeError(tr('G8 lehnt die Einstellung ab'))
        raise RuntimeError(tr('Keine Bestätigung der G8'))
    finally:os.close(fd)
device_group=card(settings)
heading(box(device_group),'Sound Blaster G8  ·  USB-1')
states={}
def session_path():
    usb=(Path('/sys/class/hidraw')/device_node().name/'device').resolve().parent.parent
    token='-'.join((usb/k).read_text().strip() for k in ('busnum','devnum'))
    folder=Path(os.getenv('XDG_RUNTIME_DIR') or Path.home()/'.cache')/'g8-companion'
    folder.mkdir(mode=0o700,parents=True,exist_ok=True)
    return folder/('confirmed-'+Path('/proc/sys/kernel/random/boot_id').read_text().strip()+'-'+token+'.json')
def show_confirmed(code,value):
    state=states[code]
    state.set_text((tr('Ein') if value else tr('Aus'))+tr(' · zuletzt bestätigt') if type(value)==bool else tr('Nicht ausgelesen'))
    for enabled,btn in state.actions.items():
        css=btn.get_style_context()
        if value is enabled:css.add_class('suggested-action')
        else:css.remove_class('suggested-action')
def restore_states():
    try:values=json.loads(session_path().read_text())
    except (OSError,ValueError,RuntimeError):values={}
    if not isinstance(values,dict):values={}
    for code in states:show_confirmed(code,values.get(str(code)))
def remember_state(path,code,value):
    try:values=json.loads(path.read_text())
    except (OSError,ValueError):values={}
    if not isinstance(values,dict):values={}
    values[str(code)]=value
    temp=path.with_suffix('.'+str(os.getpid())+'.tmp')
    temp.write_text(json.dumps(values))
    temp.replace(path)

def device_option(title,desc,code):
    line=box(device_group)
    text=box(line,True,True)
    text.set_spacing(3)
    add(text,G.Label(xalign=0)).set_markup('<b>'+title+'</b>')
    add(text,G.Label(label=desc,xalign=0,wrap=True,max_width_chars=44))
    state=add(line,G.Label(label=tr('Nicht ausgelesen'),wrap=True,max_width_chars=16))
    state.actions={}
    state.set_tooltip_text(tr('Die G8 bestätigt Änderungen. Nach einer neuen USB-Verbindung ist der Zustand offen.'))
    states[code]=state
    def write(btn,enabled):
        try:
            path=session_path()
            device_action(title,lambda:report(bytes([90,57,3,0,code,int(enabled)])))
            if session_path()!=path:raise RuntimeError(tr('G8 neu verbunden'))
            show_confirmed(code,enabled)
            remember_state(path,code,enabled)
            notice.set_text(title+tr(' · von der G8 bestätigt'))
        except Exception as exc:
            show_confirmed(code,None)
            if "path" in locals():
                try:remember_state(path,code,None)
                except OSError:pass
            notice.set_text(tr(str(exc)))
    for enabled in (False,True):
        btn=add(line,G.Button(label=tr('Ein') if enabled else tr('Aus'),valign=G.Align.CENTER))
        state.actions[enabled]=btn
        btn.connect('clicked',write,enabled)
device_option('Volume Sync',tr('Drehregler mit der Systemlautstärke koppeln. Beim Wechsel kann sich der Pegel ändern.'),28)
device_option('Sound Blaster Logo LED',tr('Beleuchtung des Logos auf der G8'),14)
def clear_states():
    for code in states:show_confirmed(code,None)
def factory_reset(*args):
    global pending,applied
    dialog=G.MessageDialog(transient_for=w,modal=True,message_type=G.MessageType.WARNING,buttons=G.ButtonsType.NONE,text=tr('G8 auf Werkseinstellungen zurücksetzen?'))
    dialog.add_button(tr('Abbrechen'),G.ResponseType.CANCEL)
    dialog.format_secondary_text(tr('Die G8 verliert ihre Geräteeinstellungen und trennt kurz die USB-Verbindung. Lokale Profile bleiben erhalten. Nimm die Kopfhörer ab und prüfe vor der Wiedergabe die Lautstärke.'))
    dialog.add_button(tr('Jetzt zurücksetzen'),G.ResponseType.OK).get_style_context().add_class('destructive-action')
    dialog.set_default_response(G.ResponseType.CANCEL)
    result=dialog.run()
    dialog.destroy()
    if result!=G.ResponseType.OK:return
    if pending:
        GLib.source_remove(pending)
        pending=0
    try:
        old_session=session_path()
        device_action('Werkseinstellungen',lambda:report(bytes.fromhex('5a9b0103')),'Gesendet')
        applied=None
        old_session.unlink(missing_ok=True)
        clear_states()
        notice.set_text(tr('Reset gesendet · USB-Verbindung wird neu aufgebaut'))
    except Exception as exc:notice.set_text(tr(str(exc)))
resetrow=box(device_group)
add(resetrow,G.Label(label=tr('Werkseinstellungen'),xalign=0),True)
reset_button=add(resetrow,G.Button(label='Reset Device'))
reset_button.connect('clicked',factory_reset)
settings.reorder_child(device_group,0)

help_btn=add(resetrow,G.MenuButton(label='ⓘ'))
help_btn.set_tooltip_text(tr('Werksreset am Gerät'))
help_pop=G.Popover.new(help_btn)
help_pop.add(G.Label(label=tr('SBX und HP/SPK gleichzeitig 5 Sekunden gedrückt halten.\nDie G8 trennt kurz die Verbindung. Lokale Profile bleiben erhalten.'),xalign=0,margin=14,wrap=True))
help_pop.get_child().show()
help_btn.set_popover(help_pop)
hardware=card(settings)
heading(box(hardware),tr('Gerätedaten'))
for f in Path('/sys/bus/usb/devices').glob('*/idProduct'):
    if f.read_text().strip()=='329b' and (f.parent/'idVendor').read_text().strip()=='041e':
        if (f.parent/'serial').exists():add(hardware,G.Label(xalign=0,label=tr('Seriennummer   ·   ')+(f.parent/'serial').read_text().strip()))
        add(hardware,G.Label(xalign=0,label=tr('USB-Geräterevision   ·   ')+(f.parent/'bcdDevice').read_text().strip()))
def show_diagnostics(*_):
    from diagnostics import make_report
    from threading import Thread
    dialog=G.Dialog(title=tr('Diagnosebericht'), transient_for=w, modal=True, use_header_bar=True)
    dialog.set_default_size(620,480)
    dialog.add_button(tr('Schließen'),G.ResponseType.CLOSE)
    body=dialog.get_content_area()
    body.set_border_width(12)
    scroll=G.ScrolledWindow()
    body.pack_start(scroll,True,True,0)
    view=G.TextView(editable=False,cursor_visible=False,monospace=True,wrap_mode=G.WrapMode.WORD_CHAR)
    scroll.add(view)
    buf=view.get_buffer()
    buf.set_text(tr('Diagnose wird gelesen …'))
    actions=box(body)
    copy_btn=add(actions,G.Button(label=tr('Kopieren')))
    save_btn=add(actions,G.Button(label=tr('Als Textdatei speichern')))
    copy_btn.set_sensitive(False)
    save_btn.set_sensitive(False)
    snapshot=last_command
    def save(_,text):
        chooser=G.FileChooserNative.new(tr('Als Textdatei speichern'),dialog,G.FileChooserAction.SAVE,tr('Speichern'),tr('Abbrechen'))
        chooser.set_current_name('G8-Companion-Diagnose.txt')
        chooser.set_do_overwrite_confirmation(True)
        try:
            if chooser.run()==G.ResponseType.ACCEPT:
                chooser.get_file().replace_contents(text.encode('utf-8'),None,False,Gio.FileCreateFlags.NONE,None)
        except GLib.Error:
            error=G.MessageDialog(transient_for=dialog,modal=True,buttons=G.ButtonsType.CLOSE,text=tr('Speichern fehlgeschlagen'))
            error.run()
            error.destroy()
        finally:chooser.destroy()
    def display(text,ok):
        if not dialog.get_visible():return False
        buf.set_text(text)
        if ok:
            copy_btn.connect('clicked',lambda *_:G.Clipboard.get(Gdk.SELECTION_CLIPBOARD).set_text(text,-1))
            save_btn.connect('clicked',save,text)
            copy_btn.set_sensitive(True)
            save_btn.set_sensitive(True)
        return False
    def collect():
        try:
            try:data=api('diagnostics')
            except (OSError,ValueError,RuntimeError):data={}
            try:values=json.loads(session_path().read_text())
            except (OSError,ValueError,RuntimeError):values={}
            confirmed={}
            for code,name in [('28','Volume Sync'),('14','Sound Blaster Logo LED')]:
                value=values.get(code) if isinstance(values,dict) else None
                confirmed[name]=(tr('Ein') if value else tr('Aus'))+tr(' · zuletzt bestätigt') if type(value) is bool else tr('Nicht ausgelesen')
            text=make_report(tr,data.get('version','1.0.5'),data.get('audio'),device_node,alsa,target,inputs,confirmed,snapshot)
            GLib.idle_add(display,text,True)
        except Exception:
            GLib.idle_add(display,tr('Diagnose konnte nicht gelesen werden'),False)
    dialog.show_all()
    Thread(target=collect,daemon=True).start()
    dialog.run()
    dialog.destroy()

add(box(hardware),G.Button(label=tr('Diagnosebericht anzeigen'))).connect('clicked',show_diagnostics)

thanks=card(settings)
heading(box(thanks),tr('Danksagung und Quellen'))
homepage=add(box(thanks),G.LinkButton.new_with_label(
    'https://github.com/Real-Serph/g8-companion-linux',
    'Project website' if language=='en' else 'Projektwebseite'))
for line in (root/('CREDITS.md' if language=='en' else 'DANK.md')).read_text().splitlines():
    if line.startswith('- ['):
        title,url=line[3:].split('](',1)
        url,desc=url.split(') – ',1)
        tile=box(thanks)
        link=add(tile,G.LinkButton.new_with_label(url,title))
        link.get_child().set_xalign(0)
        add(tile,G.Label(label=desc,xalign=0,wrap=True,max_width_chars=36),True)
    elif line.startswith('## '):heading(box(thanks),line[3:])
    elif line and not line.startswith('#'):add(thanks,G.Label(label=line,xalign=0,wrap=True,max_width_chars=62))
footer=box(layout)
footer.set_margin_start(22)
footer.set_margin_end(22)
footer.set_margin_bottom(12)
signal=add(footer,G.Label(xalign=0))
notice=add(footer,G.Label(xalign=0),True)
def button(parent,title,fn):
    b=add(parent,G.Button(label=title))
    def clicked(*args):
        try:fn()
        except Exception as e:notice.set_text(tr(str(e)))
    b.connect('clicked',clicked)
    return b
def sound():
    return dict(mode=modes[mode.get_active()],enabled=[c.get_active() for c,s in effects],amount=[int(s.get_value()) for c,s in effects],eq=enable.get_active(),bands=[int(s.get_value()) for s in bands])
def persist():
    model['sound']=sound()
    model['name']='Individuell'
    private['theme']=themes[colors.get_active()]
    api('save',config)
ready=False
pending=0
applied=None
mirroring=False
def mirror_mode(active):
    global mirroring,pending
    if active is None or active==(mode.get_active()==1):return
    if pending:
        GLib.source_remove(pending)
        pending=0
    mirroring=True
    try:
        mode.set_active(1 if active else 0)
        notice.set_text(tr('Direct Mode am Gerät aktiviert') if active else tr('Direct Mode am Gerät deaktiviert'))
    finally:mirroring=False

def check_mode():
    if not pending:
        try:mirror_mode(read_direct())
        except (OSError,RuntimeError):pass
    return True

def queue_apply():
    if mirroring:return
    global pending
    if pending:GLib.source_remove(pending)
    pending=GLib.timeout_add(260,send)
    notice.set_text(tr('Übertrage …'))
def send():
    global pending
    pending=0
    try:apply()
    except Exception as exc:notice.set_text(tr(str(exc)))
    return False

def refresh(*args):
    normal=mode.get_active()==0
    quick_eq.set_active(normal and enable.get_active())
    direct.set_active(mode.get_active()==1)
    scout.set_active(mode.get_active()==2)
    fx.set_sensitive(normal)
    eq.set_sensitive(normal)
    columns.set_sensitive(enable.get_active())
    for c,s in effects:s.set_sensitive(c.get_active())
    curve.queue_draw()
    values=sound()['bands']
    preset.handler_block(choose_id)
    preset.set_active(next((i for i,v in enumerate([*presets.values(),*custom.values()],1) if values==v),0))
    preset.handler_unblock(choose_id)
    quick_eq.set_sensitive(normal)
    if ready and not mirroring:queue_apply()
def load(data):
    mode.set_active(modes.index(data['mode']))
    for i,(c,s) in enumerate(effects):
        c.set_active(data['enabled'][i])
        s.set_value(data['amount'][i])
    enable.set_active(data['eq'])
    for s,v in zip(bands,data['bands']):s.set_value(v)
    refresh()
def choose(*args):
    name=preset.get_active_text()
    if name in {**presets,**custom}:
        queue_apply()
        values={**presets,**custom}[name]
        enable.set_active(True)
        for s,v in zip(bands,values):s.set_value(v)
def activate_profile(item):
    load(item['sound'])
    select_page(0)
    queue_apply()
def profile_editor(index=None):
    dialog=G.Dialog(title=tr('Neues Profil') if index is None else tr('Profil umbenennen'),transient_for=w,modal=True)
    header=G.HeaderBar(title=dialog.get_title(),show_close_button=True)
    dialog.set_titlebar(header)
    dialog.add_button(tr('Abbrechen'),G.ResponseType.CANCEL)
    dialog.add_button(tr('Speichern'),G.ResponseType.OK).get_style_context().add_class('suggested-action')
    dialog.get_content_area().set_margin_bottom(8)
    dialog.get_action_area().set_spacing(8)
    dialog.get_action_area().set_border_width(10)
    dialog.set_default_response(G.ResponseType.OK)
    entry=G.Entry(placeholder_text=tr('Profilname'),max_length=28,activates_default=True,margin=16)
    if index is not None:entry.set_text(saved[index]['name'])
    dialog.get_content_area().add(entry)
    dialog.show_all()
    answer=dialog.run()
    name=entry.get_text().strip()
    dialog.destroy()
    if answer!=G.ResponseType.OK:return
    names=[it['name'].casefold() for it in builtin]+[it['name'].casefold() for j,it in enumerate(saved) if j!=index]
    if not name or name.casefold() in names:raise ValueError(tr('Bitte einen freien Profilnamen wählen'))
    if index is None:
        if len(saved)>=8:raise ValueError(tr('Alle acht Speicherplätze sind belegt'))
        saved.append(dict(name=name,sound=sound()))
    else:saved[index]['name']=name
    persist()
    refill(0)
    notice.set_text(tr('Profil gespeichert'))
def overwrite(index):
    d=G.MessageDialog(transient_for=w,modal=True,buttons=G.ButtonsType.NONE,text=tr('„{}“ mit den aktuellen Klangwerten überschreiben?').format(saved[index]['name']))
    d.add_button(tr('Abbrechen'),G.ResponseType.CANCEL)
    d.add_button('OK',G.ResponseType.OK)
    answer=d.run()
    d.destroy()
    if answer==G.ResponseType.OK:
        saved[index]['sound']=sound()
        persist()
        refill(0)
def refill(index):
    for child in listing.get_children():child.destroy()
    for title,items in [(tr('Eigene Profile'),saved),(tr('Vorlagen'),builtin)]:
        if not items:continue
        heading(box(listing),title)
        grid=add(listing,G.Grid(column_spacing=10,row_spacing=10,column_homogeneous=True))
        grid.items=[]
        for i,item in enumerate(items):
            tile=G.Box(orientation=G.Orientation.VERTICAL,spacing=5,hexpand=True)
            tile.get_style_context().add_class('card')
            grid.items.append(tile)
            grid.attach(tile,i%2,i//2,1,1)
            line=box(tile)
            name=item['name']
            action=add(line,G.Button(),True)
            action.get_style_context().add_class('profile')
            label=G.Label(xalign=0,ellipsize=3)
            action.add(label)
            active=item['sound']==sound()
            if active:tile.get_style_context().add_class('chosen')
            label.set_markup('<b>'+('✓  ' if active else '')+GLib.markup_escape_text(tr(name) if items is builtin else name)+'</b>')
            action.connect('clicked',lambda btn,p=item:activate_profile(p))
            if items is saved:
                menu=add(line,G.MenuButton(label='⋯'))
                pop=G.Popover.new(menu)
                actions=G.Box(orientation=G.Orientation.VERTICAL,margin=6,spacing=4)
                pop.add(actions)
                for caption,fn in [(tr('Umbenennen'),profile_editor),(tr('Aktualisieren'),overwrite),(tr('Löschen'),delete)]:
                    button(actions,caption,lambda f=fn,n=i,popover=pop:(popover.popdown(),f(n)))
                actions.show_all()
                menu.set_popover(pop)
            data=item['sound']
            desc=descriptions.get(name,tr('Eigene Klangeinstellungen'))
            summary=add(tile,G.Button(label=desc))
            summary.get_child().set_xalign(0)
            summary.get_child().set_line_wrap(True)
            summary.get_style_context().add_class('profile')
            summary.connect('clicked',lambda btn,p=item:activate_profile(p))
            detail=add(tile,G.Expander(label=tr('Reglerwerte')))
            bits=[k+' '+str(v) for k,v,on in zip(['Surround','Crystalizer','Bass','Smart Volume','Dialog+'],data['amount'],data['enabled']) if on]
            if data['eq']:bits.append('EQ (dB) · '+' / '.join(map(str,data['bands'])))
            detail.add(G.Label(label=' · '.join(bits) if data['mode']=='normal' and bits else {'normal':tr('Effekte aus'),'direct':'Direct Mode','scout':'Scout Mode'}[data['mode']],wrap=True,max_width_chars=30,xalign=0))
        grid.connect('size-allocate',profile_width)
    listing.show_all()
def profile_width(grid,rect):
    cols=2 if rect.width>=650 else 1
    if getattr(grid,'cols',2)==cols:return
    grid.cols=cols
    for i,tile in enumerate(grid.items):
        grid.child_set_property(tile,'left-attach',i%cols)
        grid.child_set_property(tile,'top-attach',i//cols)
def delete(i):
    dialog=G.MessageDialog(transient_for=w,modal=True,message_type=G.MessageType.QUESTION,buttons=G.ButtonsType.NONE,text=tr('Profil „{}“ löschen?').format(saved[i]['name']))
    dialog.add_button(tr('Abbrechen'),G.ResponseType.CANCEL)
    dialog.add_button('OK',G.ResponseType.OK)
    answer=dialog.run()
    dialog.destroy()
    if answer!=G.ResponseType.OK:return
    saved.pop(i)
    refill(0)
    persist()
def apply():
    global applied
    device_action('Klang übertragen',lambda:api('apply',sound()))
    GLib.timeout_add(1000,read_formats)
    applied=sound()
    notice.set_text(tr('Klang übertragen'))
    persist()
factory=[]
for title,values in [('Gaming',[25,45,15,0,10]),('Musik',[0,30,18,0,0]),('Filme',[35,35,20,10,25]),('FPS · Schritte',[15,30,0,0,15])]:
    item=copy.deepcopy(neutral)
    item.update(enabled=[bool(v) for v in values],amount=values,eq=True,bands=presets[{'Gaming':'FPS · Schritte','Filme':'Film'}.get(title,title)])
    factory.append(dict(name=title,sound=item))
builtin=[dict(name='Onboard',sound=onboard),dict(name='Neutral',sound=neutral)]+factory
descriptions={'Onboard':tr('Crystalizer auf 50'),'Neutral':tr('Alle Effekte aus'),'Gaming':tr('Räumlicher Spielklang'),'Musik':tr('Mehr Bass und klare Höhen'),'Filme':tr('Stimmen und Surround'),'FPS · Schritte':tr('Schritte deutlicher hören')}
button(row,tr('+ Neues Profil'),profile_editor)
def update_eq(remove=False):
    name=preset.get_active_text() if remove else eqname.get_text().strip()
    if remove:
        if name not in custom:raise ValueError(tr('Eigenes EQ-Profil wählen'))
        confirm=G.MessageDialog(transient_for=w,modal=True,buttons=G.ButtonsType.NONE,text=tr('„{}“ löschen?').format(name))
        confirm.add_button(tr('Abbrechen'),G.ResponseType.CANCEL)
        confirm.add_button('OK',G.ResponseType.OK)
        answer=confirm.run()
        confirm.destroy()
        if answer!=G.ResponseType.OK:return
        del custom[name]
    else:
        if not name or name in [*presets,*custom,'Individuell']:raise ValueError(tr('Bitte neuen EQ-Namen eingeben'))
        custom[name]=sound()['bands']
        eqname.set_text('')
    preset.handler_block(choose_id)
    preset.remove_all()
    fill_presets()
    preset.set_active(0 if remove else len(presets)+len(custom))
    preset.handler_unblock(choose_id)
    persist()
button(eq.get_children()[0],tr('Speichern'),update_eq)
button(eq.get_children()[0],tr('Löschen'),lambda:update_eq(True))
button(footer,tr('Erneut senden'),queue_apply)
choose_id=preset.connect('changed',choose)
load(model.get('sound',onboard))
ready=True
for c,s in effects:
    c.connect('notify::active',refresh)
    s.connect('value-changed',refresh)
def toggle_mode(widget,param,index):
    if mirroring:return
    if widget.get_active():mode.set_active(index)
    elif mode.get_active()==index:mode.set_active(0)
direct.connect('notify::active',toggle_mode,1)
scout.connect('notify::active',toggle_mode,2)
quick_eq.connect('notify::active',lambda widget,param: enable.set_active(widget.get_active()) if mode.get_active()==0 else refresh())
mode.connect('changed',refresh)
enable.connect('toggled',refresh)
for s in bands:s.connect('value-changed',refresh)
sync=False
def pretty(raw):
    import re
    match=re.search(r'(?:s|float|u)([0-9]+)\w* (\d+)ch (\d+)Hz',raw)
    if not match:return raw
    bits,count,hz=match.groups()
    return f'{bits} Bit · {int(hz)/1000:g} kHz · '+('Stereo' if count=='2' else count+tr(' Kanäle'))
def connection(error,audio):
    if error=='G8 nicht gefunden':
        color,title='#ff5353','Offline'
    elif error or not audio:
        color,title='#ff902e',tr('Eingeschränkter Zugriff')
    else:
        color,title='#42d99a',tr('Verbunden')
    status.set_markup(f'<span foreground="{color}">●</span>  {title}  ·  USB-1')
    status.set_tooltip_text(tr(error) or (None if audio else tr('Audioausgang fehlt')))
def poll():
    global sync
    sync=True
    try:
        data=api('status')
        audio=data.get('audio')
        if data.get('error'):clear_states()
        else:restore_states()
        signal.set_text(pretty(audio['format']) if audio else '')
        connection(data.get('error'),audio)
        for widget in [volume,mute]:widget.set_sensitive(bool(audio))
        if audio:
            if 'balance' not in globals() and not volume.has_grab():volume.set_value(audio['volume'])
            mute.set_active(audio['mute'])
    except Exception as e:
        connection(str(e),None)
        for widget in [volume,mute]:widget.set_sensitive(False)
    finally:sync=False
    return True
def change(widget):
    if sync:return
    try:
        if widget==mute:api('volume',{'mute':mute.get_active()})
        elif 'balance' in globals():set_output_levels()
        else:api('volume',{'volume':int(volume.get_value())})
    except Exception as e:notice.set_text(tr(str(e)))
volume.connect('value-changed',change)
mute.connect('toggled',change)
poll()
check_mode()
GLib.timeout_add(950,check_mode)
GLib.timeout_add_seconds(3,poll)
bar=G.HeaderBar(show_close_button=True)
bar.pack_start(brand)
tabs.set_show_tabs(False)
import re
def label_in(parent,text):
    return add(parent,G.Label(label=text,xalign=0,wrap=True,max_width_chars=68))
def alsa(*args):
    cards=[f.parent.name[4:] for f in Path('/proc/asound').glob('card[0-9]*/usbid') if f.read_text().strip().lower()=='041e:329b']
    if len(cards)!=1:raise RuntimeError(tr('G8 USB-1 nicht eindeutig verbunden'))
    result=subprocess.run(['amixer','-c',cards[0],*args],capture_output=True,text=True,timeout=3)
    if result.returncode:raise RuntimeError(result.stderr.strip()[:90])
    return result.stdout
mixer=page('Mixer')
panels=box(mixer)
a=box(panels,True,True)
b=box(panels,True,True)
panels.set_homogeneous(True)
channels={}
busy=False
read_timer=0
def defer_read():
    global read_timer
    if read_timer:GLib.source_remove(read_timer)
    read_timer=GLib.timeout_add(125,finish_read)
def finish_read():
    global read_timer
    read_timer=0
    read_mixer()
    return False
def write_level(widget,source,direction):
    if busy:return
    checks,sliders=channels[source,direction]
    try:
        if widget==checks:
            value=('unmute' if checks.get_active() else 'mute') if direction=='Playback' else ('cap' if checks.get_active() else 'nocap')
        else:value=','.join(str(int(sl.get_value())) for sl in sliders)
        alsa('sset',source,direction.lower(),value)
        defer_read()
    except Exception as exc:notice.set_text(tr(str(exc)));defer_read()
def section(parent,title,names,direction):
    group=card(parent)
    heading(box(group),title)
    for source in names:
        line=box(group)
        add(line,G.Label(label=source,xalign=0),True)
        switch=add(line,G.Switch(valign=G.Align.CENTER))
        pair=[]
        for channel in ['L','R']:
            r=box(group)
            add(r,G.Label(label=channel))
            sl=scale(r,0,146 if direction=='Playback' else 57)
            sl.set_draw_value(False)
            pair.append(sl)
            level=add(r,G.Label(label='—',xalign=1))
            level.set_width_chars(10)
            sl.db=level
            sl.callback=sl.connect('value-changed',write_level,source,direction)
        channels[source,direction]=(switch,pair)
        switch.connect('notify::active',lambda obj,param,n=source,d=direction:write_level(obj,n,d))
section(a,tr('Mithören'),['Line In','External Mic','S/PDIF In'],'Playback')
section(b,tr('Aufnahme'),['Line In','External Mic','S/PDIF In','What U Hear'],'Capture')
record=page(tr('Aufnahme'))
capture=card(record)
heading(box(capture),tr('Aufnahmequelle der G8'))
inputs=['Line In','External Mic','S/PDIF In','What U Hear']
choices=[]
selection=add(capture,G.Grid(column_spacing=8,row_spacing=8))
selection.set_column_homogeneous(True)
def selected_input():
    return inputs[next(i for i,c in enumerate(choices) if c.get_active())]
def set_source(widget,name):
    if busy or not widget.get_active():return
    stop_meter()
    try:alsa('sset','PCM Capture Source',name)
    except Exception as e:notice.set_text(tr(str(e)))
    read_mixer()
for name in inputs:
    choice=G.RadioButton.new_with_label_from_widget(choices[0] if choices else None,{'External Mic':tr('Mikrofon')}.get(name,name))
    selection.attach(choice,len(choices),0,1,1)
    choice.set_mode(False)
    choice.get_style_context().add_class('source')
    choice.connect('toggled',set_source,name)
    choices.append(choice)
record_body=box(record)
record_body.set_homogeneous(True)
controls={}
for direction,title in [('Capture',tr('Aufnahme aktiv')),('Playback',tr('Mithören'))]:
    group=card(record_body,True)
    line=box(group)
    heading(line,title)
    active=add(line,G.Switch(valign=G.Align.CENTER))
    linked=add(group,G.CheckButton(label=tr('Kanäle koppeln')))
    linked.set_active(True)
    sliders=[]
    def mirror(widget,param,d=direction):
        if not busy:
            sw,pair=channels[selected_input(),d]
            sw.set_active(widget.get_active())
    active.connect('notify::active',mirror)
    for i,name in enumerate([tr('Links'),tr('Rechts')]):
        line=box(group)
        add(line,G.Label(label=name,width_chars=6,xalign=0))
        slider=scale(line,0,57 if direction=='Capture' else 146)
        slider.set_draw_value(False)
        slider.db=add(line,G.Label(width_chars=10,xalign=1))
        sliders.append(slider)
        def adjust(widget,d=direction,n=i):
            if busy:return
            check,pair=channels[selected_input(),d]
            target_pair=pair if controls[d][2].get_active() else [pair[n]]
            if len(target_pair)==2:
                other=controls[d][1][1-n]
                other.handler_block(other.adjust_id)
                other.set_value(widget.get_value())
                other.handler_unblock(other.adjust_id)
            for sl in target_pair:sl.handler_block(sl.callback)
            for sl in target_pair:sl.set_value(widget.get_value())
            for sl in target_pair:sl.handler_unblock(sl.callback)
            write_level(pair[n],selected_input(),d)
        slider.adjust_id=slider.connect('value-changed',adjust)
    controls[direction]=(active,sliders,linked,group)
def update_input():
    for d,(switch,pair,link,group) in controls.items():
        key=(selected_input(),d)
        group.set_sensitive(key in channels)
        if key not in channels:
            switch.set_active(False)
            for s in pair:s.set_value(0);s.db.set_text('—')
            continue
        check,levels=channels[key]
        switch.set_active(check.get_active())
        for s,v in zip(pair,levels):
            s.set_value(v.get_value())
            s.db.set_text(v.db.get_text())
meterbox=card(record)
line=box(meterbox)
heading(line,tr('Eingangspegel'))
warning=add(line,G.Label())
meter=add(line,G.ToggleButton(label=tr('Live-Pegel')))
bars=[]
for name in ['L','R']:
    line=box(meterbox)
    add(line,G.Label(label=name))
    bars.append(add(line,G.LevelBar.new_for_interval(0,1),True))
reader=None
watch=0
def stop_meter():
    global reader,watch
    if watch:GLib.source_remove(watch);watch=0
    if reader:
        reader.terminate()
        reader.wait()
        reader.stdout.close()
        reader=None
    for level in bars:level.set_value(0)
    warning.set_text('')
    if meter.get_active():meter.set_active(False)
    return False
def sample():
    global watch
    import os,array,math
    if reader.poll() is not None:
        watch=0
        stop_meter()
        warning.set_text(tr('Eingang nicht verfügbar'))
        return False
    try:buf=os.read(reader.stdout.fileno(),65536)
    except BlockingIOError:return True
    if len(buf)<4:return True
    values=array.array('h',buf[:len(buf)//4*4])
    peaks=[max(map(abs,values[i::2]))/32768 for i in (0,1)]
    for bar,v in zip(bars,peaks):bar.set_value(max(0,1+math.log10(max(.001,v))/3))
    warning.set_text(tr('Übersteuerung') if max(peaks)>=.999 else '')
    return True
def toggle_meter(widget):
    global reader,watch
    if not widget.get_active():return stop_meter()
    import os
    try:
        reader=subprocess.Popen(['parec','--raw','--device='+target('sources'),'--format=s16le','--channels=2','--rate=48000','--latency-msec=40'],stdout=subprocess.PIPE)
        os.set_blocking(reader.stdout.fileno(),False)
        watch=GLib.timeout_add(50,sample)
    except Exception as e:stop_meter();notice.set_text(tr(str(e)))
meter.connect('toggled',toggle_meter)
def read_mixer():
    global busy
    busy=True
    try:
        raw=alsa()
        for (src,direction),(toggle,pair) in channels.items():
            block=raw.split("Simple mixer control '"+src+"',0")[1].split('Simple mixer control')[0]
            vals=re.findall(direction+r' (\d+) \[\d+%\] \[([^\]]+)\] \[(on|off)\]',block)
            if len(vals)!=2:raise ValueError(tr('Unbekanntes Kanalformat'))
            toggle.set_active(vals[0][2]=='on')
            for sl,(value,db,state) in zip(pair,vals):
                sl.set_value(int(value))
                sl.db.set_text(db)
        selected=inputs.index(re.search("Item0: '([^']+)'",raw.split("Simple mixer control 'PCM Capture Source',0")[1].split("Simple mixer control")[0])[1])
        choices[selected].set_active(True)
        update_input()
        panels.set_sensitive(True)
        record.set_sensitive(True)
    except Exception as e:
        panels.set_sensitive(False)
        record.set_sensitive(False)
        notice.set_text('Mixer · '+str(e))
    finally:busy=False
button(mixer,tr('Pegel neu einlesen'),read_mixer)
play=page(tr('Wiedergabe'))
output=card(play)
top=box(output)
heading(top,'Sound Blaster G8  ·  USB-1')
default_badge=add(top,G.Label(label=tr('✓  Standardausgabe')))
def target(kind='sinks'):
    names=[line.split()[1] for line in subprocess.check_output(['pactl','list','short',kind],text=True).splitlines() if 'Sound_Blaster_G8_USB-1' in line and not line.split()[1].endswith('.monitor') and line.startswith(tuple('0123456789'))]
    if len(names)!=1:raise ValueError(tr('Kein eindeutiger G8-Ausgang'))
    return names[0]
def default_output():
    subprocess.run(['pactl','set-default-sink',target()],check=True)
    notice.set_text(tr('G8 als Standardausgabe gesetzt'))
    update_output()
default_btn=button(top,tr('Als Standardausgabe festlegen'),default_output)

def test_channel(side):
    import struct,math
    channel=target()
    samples=bytearray()
    for i in range(16800):
        value=int(1200*math.sin(2*math.pi*440*i/48000)*min(1,i/900,(16800-i)/900))
        samples.extend(struct.pack('<hh',value if side==0 else 0,value if side==1 else 0))
    subprocess.run(['paplay','--raw','--device='+channel,'--rate=48000','--channels=2','--format=s16le'],input=samples,check=True)
def format_card(parent,title):
    group=card(parent)
    row=box(group)
    heading(row,title)
    active=add(row,G.Label(xalign=1))
    options=box(group)
    return active,options
out_spec=format_card(play,tr('Audioqualität'))
in_spec=format_card(record,tr('Aufnahmequalität'))
def parse_usb(part):
    values=[]
    current=None
    alt=re.search(r'Altset\s*=\s*(\d+)',part)
    freq=re.search(r'(?:Momentary|Momentaneous) freq\s*=\s*(\d+)',part)
    for block in re.split(r'(?m)^\s*Interface\s+(?=\d)',part)[1:]:
        fields=dict(re.findall(r'(?m)^\s*(Channels|Rates|Bits):\s*([^\n]+)',block))
        if not all(k in fields for k in ('Channels','Rates','Bits')):continue
        slot=re.search(r'Altset\s+(\d+)',block)
        rates=[int(r.strip()) for r in fields['Rates'].split(',') if r.strip().isdigit()]
        for rate in rates:
            item=(rate,fields['Channels'].strip(),fields['Bits'].strip())
            if item not in values:values.append(item)
            if alt and slot and alt[1]==slot[1] and (len(rates)==1 or (freq and abs(rate-int(freq[1]))<100)):
                current=item
    return values,current
import threading
requests={}
switching=False
def set_usb(direction,item):
    capture=direction=='Capture'
    device=target('sources' if capture else 'sinks')
    def execute(*args):
        return subprocess.check_output(args,timeout=5,text=True,stderr=subprocess.STDOUT)
    def lookup():
        ids=[obj['id'] for obj in json.loads(execute('pw-dump')) if obj['type']=='PipeWire:Interface:Node' and obj.get('info',{}).get('props',{}).get('node.name')==device]
        if len(ids)!=1:raise RuntimeError(tr('G8 nicht eindeutig erkannt'))
        return str(ids[0])
    node=lookup()
    props=execute('pw-cli','enum-params',node,'Props')
    def field(name):
        return re.search(r'String "'+re.escape(name)+r'"\s+(?:String|Int) "?([^"\n]+)',props)[1].strip()
    previous=(field('audio.format'),int(field('audio.rate')),field('audio.allowed-rates'))
    def configure(fmt,rate,allowed):
        if lookup()!=node:raise RuntimeError(tr('G8 neu verbunden · bitte nochmals auswählen'))
        params='{ params = [ "audio.format" '+json.dumps(fmt)+' "audio.rate" '+str(rate)+' "audio.allowed-rates" '+json.dumps(allowed)+' ] }'
        execute('pw-cli','set-param',node,'Props',params)
        cmd='suspend-source' if capture else 'suspend-sink'
        try:execute('pactl',cmd,device,'1')
        finally:execute('pactl',cmd,device,'0')
    try:
        if item:
            rate,ch,bits=item
            configure({'24':'S24LE','32':'S32LE'}[bits],rate,f'[ {rate} ]')
        else:configure('UNKNOWN',0,'[ ]')
    except Exception:
        if lookup()==node:configure(*previous)
        raise
def choose_usb(btn,direction,item):
    global switching
    if switching:return
    if direction=='Capture':stop_meter()
    switching=True
    for _,group in (out_spec,in_spec):group.set_sensitive(False)
    def finish(error):
        global switching
        switching=False
        if not error:requests[direction]=item
        for _,group in (out_spec,in_spec):
            group.set_sensitive(True)
            group.last=None
        read_formats()
        notice.set_text(error or (tr('Format angefordert') if item else tr('Automatische Formatwahl')))
        return False
    def run():
        try:set_usb(direction,item)
        except Exception as exc:GLib.idle_add(finish,str(exc)[:85])
        else:GLib.idle_add(finish,'')
    threading.Thread(target=run,daemon=True).start()

def read_formats():
    try:
        cards=[f.parent for f in Path('/proc/asound').glob('card[0-9]*/usbid') if f.read_text().strip().lower()=='041e:329b']
        if len(cards)!=1:raise ValueError()
        stream=(cards[0]/'stream0').read_text()
    except (OSError,ValueError):stream=''
    for (active,options),direction in [(out_spec,'Playback'),(in_spec,'Capture')]:
        part=stream.split(direction+':')[-1].split('Capture:')[0] if direction+':' in stream else ''
        values,current=parse_usb(part)
        signature=(tuple(values),current,'Running' in part)
        if getattr(options,'last',None)==signature:continue
        options.last=signature
        for child in options.get_children():child.destroy()
        active.set_text((tr('Aktiv') if signature[2] else tr('Bereit')) if values else tr('Keine USB-Formate erkannt'))
        options.set_orientation(G.Orientation.VERTICAL)
        for depth in sorted(set(v[2] for v in values)):
            line=box(options)
            add(line,G.Label(label=depth+' Bit  ·  Stereo' if all(v[1]=='2' for v in values) else depth+' Bit',xalign=0,width_chars=17))
            for rate,ch,bits in values:
                if bits!=depth:continue
                item=(rate,ch,bits)
                title=f'{rate/1000:g} kHz'
                if language=='de':title=title.replace('.',',')
                selected=requests.get(direction)==item
                btn=add(line,G.Button(label=('✓  ' if current==item else '')+title),True)
                btn.set_size_request(108,36)
                if selected or (not requests.get(direction) and current==item):
                    btn.get_style_context().add_class('suggested-action')
                btn.set_sensitive(len(values)>1 and bits in ('24','32'))
                btn.connect('clicked',choose_usb,direction,item)
        if len(values)>1:
            auto=add(options,G.Button(label=tr('Automatisch')))
            auto.connect('clicked',choose_usb,direction,None)
            if requests.get(direction) and not current:active.set_text(tr('Gewählt · wartet auf Stream'))
            elif requests.get(direction) and current!=requests[direction]:active.set_text(tr('Abweichendes Format aktiv'))
        options.show_all()
    return False
def tick_formats():
    if tabs.get_current_page() in (5,6):read_formats()
    return True
GLib.timeout_add_seconds(2,tick_formats)
button(output,tr('Audioausgang in der Übersicht wählen'),lambda:select_page(0))
controls_out=box(play)
controls_out.set_homogeneous(True)
levels=card(controls_out,True)
row=box(levels)
heading(row,tr('Lautstärke'))
silence=add(row,G.ToggleButton(label=tr('Stumm')))
gain=scale(levels,0,100)
gain.set_value_pos(G.PositionType.RIGHT)
gain.connect('value-changed',lambda obj:volume.set_value(obj.get_value()) if not sync else None)
silence.connect('toggled',lambda obj:mute.set_active(obj.get_active()) if not sync else None)
heading(box(levels),'Balance')
balance=scale(levels,-100,100)
balance.set_draw_value(False)
lr=box(levels)
add(lr,G.Label(label=tr('Links')),True)
button(lr,tr('Mitte'),lambda:balance.set_value(0))
add(lr,G.Label(label=tr('Rechts')),True)
def set_output_levels():
    amount=int(volume.get_value())
    offset=int(balance.get_value())
    l=amount*(100-max(0,offset))//100
    r=amount*(100+min(0,offset))//100
    subprocess.run(['pactl','set-sink-volume',target(),str(l)+'%',str(r)+'%'],check=True)
    if gain.get_value()!=amount:gain.set_value(amount)
def on_balance(*args):
    if not sync:
        try:set_output_levels()
        except Exception as e:notice.set_text(tr(str(e)))
balance.connect('value-changed',on_balance)
def update_output():
    global sync
    sync=True
    try:
        device=target()
        default=subprocess.check_output(['pactl','get-default-sink'],text=True).strip()==device
        default_badge.set_visible(default)
        default_btn.set_visible(not default)
        raw=subprocess.check_output(['pactl','get-sink-volume',device],text=True)
        l,r=[int(n) for n in re.findall(r'(\d+)%',raw)[:2]]
        if not any(x.has_grab() for x in [gain,balance,volume]):
            gain.set_value(max(l,r))
            volume.set_value(max(l,r))
            balance.set_value(round((r-l)*100/max(l,r)) if max(l,r) else 0)
        silence.set_active(mute.get_active())
        controls_out.set_sensitive(True)
        default_btn.set_sensitive(True)
    except Exception as e:
        default_badge.hide()
        controls_out.set_sensitive(False)
        default_btn.set_sensitive(False)
        if tr('Kein eindeutiger G8-Ausgang') not in str(e):notice.set_text(tr(str(e)))
    finally:sync=False
    return True
testbox=card(controls_out,True)
heading(box(testbox),tr('Kanaltest'))
testrow=box(testbox,expand=True)
testrow.set_homogeneous(True)
def play_test(btn,index):
    btn.get_style_context().add_class('suggested-action')
    def run():
        try:test_channel(index)
        except Exception as exc:notice.set_text(tr(str(exc)))
        finally:btn.get_style_context().remove_class('suggested-action')
        return False
    GLib.timeout_add(60,run)
for index,title in enumerate([tr('◀   Links'),tr('Rechts   ▶')]):
    btn=add(testrow,G.Button(label=title),True)
    btn.connect('clicked',play_test,index)
label_in(testbox,tr('Kurzer Testton · 440 Hz'))
def set_decoder(value):
    import struct
    if mode.get_active()==1:raise RuntimeError(tr('Direct Mode zuerst ausschalten'))
    packet=bytes.fromhex('5a 12 07 01 97 02')+struct.pack('<f',value)
    device_action('Decoder',lambda:report(packet))
    for code,btn in decoder_buttons.items():
        css=btn.get_style_context()
        if code==value:css.add_class('suggested-action')
        else:css.remove_class('suggested-action')
    decoder_state.set_text(tr('Zuletzt bestätigt · ')+decoder_buttons[value].get_label())
decoder=card(play)
decoder_line=box(decoder)
heading(decoder_line,'Dolby Digital · Decoder')
decoder_state=add(decoder_line,G.Label(label=tr('Status unbekannt')))
label_in(decoder,tr('Dynamik bei Dolby-Digital-Signalen an der G8. Im Direct Mode sind die Effekte umgangen.'))
decoder_row=box(decoder)
decoder_row.set_homogeneous(True)
decoder_buttons={}
for code,title in [(2,'Normal'),(1,'Full'),(3,'Night')]:
    decoder_buttons[code]=button(decoder_row,title,lambda v=code:set_decoder(v))
def decoder_sensitive(*args):
    decoder_row.set_sensitive(mode.get_active()!=1)
mode.connect('changed',decoder_sensitive)
decoder_sensitive()

# PipeWire filter chain: sum the low band to mono and retain stereo above the crossover.
def graph_config(count,hz,device,sink):
    speakers=['FL','FR','FC','LFE','RL','RR','SL','SR'][:count]
    nodes=[]
    links=[]
    def node(name,label,control=None):
        data=dict(name=name,type='builtin',label=label)
        if control:data['control']=control
        nodes.append(data)
    def wire(src,end):
        links.append(dict(output=src,input=end))
    for ch in speakers:node(ch,'copy')
    for ch in ['FL','FR']:
        weights={ch:1,'FC':.707,'RL' if ch=='FL' else 'RR':.707,'SL' if ch=='FL' else 'SR':.707}
        weights={k:v for k,v in weights.items() if k in speakers}
        norm=sum(weights.values())+(.5 if count>2 else 0)
        node('mix'+ch,'mixer',{'Gain '+str(i):v/norm for i,v in enumerate(weights.values(),1)})
        for i,k in enumerate(weights,1):wire(k+':Out','mix'+ch+':In '+str(i))
        node('split'+ch,'copy')
        wire('mix'+ch+':Out','split'+ch+':In')
    gains={'Gain 1':.5,'Gain 2':.5}
    if count>2:gains['Gain 3']=.5/norm
    node('sum','mixer',gains)
    if count>2:wire('LFE:Out','sum:In 3')
    node('mono','copy')
    for k in range(2):
        node('low'+str(k),'bq_lowpass',{'Freq':hz,'Q':.7071})
    wire('sum:Out','low0:In')
    wire('low0:Out','low1:In')
    wire('low1:Out','mono:In')
    for i,ch in enumerate(['FL','FR'],1):
        wire('split'+ch+':Out','sum:In '+str(i))
        for k in range(2):node(ch+str(k),'bq_highpass',{'Freq':hz,'Q':.7071})
        wire('split'+ch+':Out',ch+'0:In')
        wire(ch+'0:Out',ch+'1:In')
        node('ear'+ch,'mixer',{'Gain 1':1.,'Gain 2':1.})
        wire(ch+'1:Out','ear'+ch+':In 1')
        wire('mono:Out','ear'+ch+':In 2')
    return {'node.description':tr('G8 Companion · Kopfhörer'),'filter.graph':dict(nodes=nodes,links=links,inputs=[n+':In' for n in speakers],outputs=['earFL:Out','earFR:Out']),
        'capture.props':{'node.name':sink,'media.class':'Audio/Sink','audio.position':speakers,'priority.session':1,'node.virtual':True},
        'playback.props':{'node.name':sink+'.out','target.object':device,'node.dont-fallback':True,'node.dont-reconnect':True,'node.passive':True,'audio.position':['FL','FR'],'stream.dont-remix':True}}
hp=card(play)
heading(box(hp),tr('Kopfhörer · PipeWire'))
hp_line=box(hp)
hp_type=combo(hp_line,['Stereo','5.1 → Stereo','7.1 → Stereo'])
hp_type.set_active(0)
hp_label=add(hp_line,G.Label(label=tr('Trennfrequenz')))
hz_slider=scale(hp_line,40,200)
hz_slider.set_value(80)
hz_slider.set_draw_value(False)
hz_text=add(hp_line,G.Label(label='80 Hz',width_chars=7))
hz_slider.connect('value-changed',lambda sl:hz_text.set_text(str(int(sl.get_value()))+' Hz'))
label_in(hp,tr('Unterhalb der Trennfrequenz werden die Bässe beider Kanäle zusammengeführt. Wähle „G8 Companion · Kopfhörer“ im Player. Der virtuelle Ausgang bleibt bis zum Beenden der App verfügbar.'))
hp_action=box(hp)
hp_action.set_orientation(G.Orientation.HORIZONTAL)
hp_state=add(hp_action,G.Label(label=tr('Aus'),xalign=0),True)
filter_proc=None
def stop_hp():
    global filter_proc
    if filter_proc:
        filter_proc.terminate()
        try:filter_proc.wait(timeout=2)
        except subprocess.TimeoutExpired:filter_proc.kill();filter_proc.wait()
        filter_proc=None
    hp_state.set_text(tr('Aus'))
def start_hp():
    global filter_proc
    device=target()
    hz=int(hz_slider.get_value())
    count=[2,6,8][hp_type.get_active()]
    stop_hp()
    sink='g8_companion_hp_'+str(os.getpid())
    params=json.dumps(graph_config(count,hz,device,sink),ensure_ascii=False)
    import tempfile
    with tempfile.NamedTemporaryFile(mode='w',suffix='.conf',delete=False) as file:
        file.write('context.spa-libs = { audio.convert.* = audioconvert/libspa-audioconvert support.* = support/libspa-support }\ncontext.modules = [ { name = libpipewire-module-protocol-native } { name = libpipewire-module-client-node } { name = libpipewire-module-adapter } { name = libpipewire-module-filter-chain args = '+params+' } ]')
    try:
        filter_proc=subprocess.Popen(['pipewire','-c',file.name],stdout=subprocess.DEVNULL)
    finally:
        GLib.timeout_add(4500,lambda:Path(file.name).unlink(missing_ok=True))
    def check():
        if filter_proc is None or filter_proc is not started:return False
        raw=subprocess.check_output(['pactl','list','short','sinks'],text=True)
        if sink in raw:
            hp_state.set_text(hp_type.get_active_text()+' · '+str(hz)+' Hz')
            return False
        if filter_proc.poll() is not None or time.monotonic()>deadline:
            stop_hp()
            hp_state.set_text(tr('Filterstart fehlgeschlagen'))
            return False
        return True
    started=filter_proc
    deadline=time.monotonic()+3
    hp_state.set_text(tr('Starte …'))
    GLib.timeout_add(200,check)
button(hp_action,tr('Filter aktivieren'),start_hp)
button(hp_action,tr('Ausschalten'),stop_hp)

play.reorder_child(hp,2)
play.reorder_child(decoder,3)
nav=box(sidebar,True)
sidebar.reorder_child(nav,0)
nav.set_spacing(4)
links=[]
def select_page(n):
    tabs.set_current_page(n)
    for i,link in links:
        css=link.get_style_context()
        if i==n:css.add_class('current')
        else:css.remove_class('current')
    if n==3:restore_states()
    if n==2:refill(0)
    if n in [4,5]:read_mixer()
    if n==6:update_output()
    if n!=5:stop_meter()
    if n in (5,6):read_formats()
for i,title in [(0,tr('Übersicht')),(1,'Equalizer'),(2,tr('Profile')),(4,'Mixer'),(6,tr('Wiedergabe')),(5,tr('Aufnahme')),(3,tr('Einstellungen'))]:
    link=add(nav,G.Button(label=title))
    link.get_child().set_xalign(0)
    link.connect('clicked',lambda btn,n=i:select_page(n))
    links.append((i,link))
bar.set_custom_title(G.Label(label=''))
w.set_titlebar(bar)
def adapt(widget,rect):
    vertical=G.Orientation.VERTICAL
    horizontal=G.Orientation.HORIZONTAL
    body.set_orientation(vertical if rect.width<735 else horizontal)
    right.set_valign(G.Align.START if rect.width<735 else G.Align.CENTER)
    for parent,threshold in [(record_body,810),(controls_out,760),(top,600)]:
        parent.set_orientation(vertical if rect.width<threshold else horizontal)
    cols=2 if rect.width<700 else 4
    if getattr(selection,'cols',4)!=cols:
        selection.cols=cols
        for i,child in enumerate(choices):
            selection.child_set_property(child,'left-attach',i%cols)
            selection.child_set_property(child,'top-attach',i//cols)
tabs.connect('size-allocate',adapt)
w.show_all()
select_page(3 if '--settings' in sys.argv else 0)
read_route()
GLib.timeout_add(1250,read_route)
read_mixer()
read_formats()
update_output()
GLib.timeout_add_seconds(3,update_output)
w.connect('delete-event',lambda *_:stop_meter())
appearance()
print(status.get_text(),notice.get_text(),flush=True)
try:G.main()
finally:
    stop_hp()
    if pending:
        GLib.source_remove(pending)
        send()
    try:persist()
    finally:
        proc.terminate()
        proc.wait()

if restart_requested:
    os.execv(sys.executable,[sys.executable,str(root/'start.py'),'--settings'])
