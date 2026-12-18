import pymupdf as f
from colorsys import hsv_to_rgb
from math import sin
from retrieval.paths import DOCUMENTS
doc=f.open()
ink='102E38'
red='B3341E'
paper='FBF6E9'
def c(s):return tuple(bytes.fromhex(s)[i]/255 for i in range(3))
def rect(x,y,w,h,col): p.draw_rect((x,y,x+w,y+h),color=None,fill=c(col))
def txt(x,y,t,z=14,font='arial',col=ink):
    assert x+fonts[font].text_length(t,fontsize=z)<592,t
    p.insert_text((x,y),t,fontname=font,fontfile='C:/Windows/Fonts/'+font+'.ttf',fontsize=z,color=c(col))
fonts={a:f.Font(fontfile='C:/Windows/Fonts/'+a+'.ttf') for a in ('arial','arialbd','georgia','georgiab','consola')}
import random
rng=random.Random(44)
navy='101B35'
blue='92D9FF'
gold='FFAE69'
def dot(x,y,r,col):
    p.draw_circle((x,y),r,color=None,fill=c(col))
def star(x,y,r,col):
    for i in range(10,0,-1):
        p.draw_circle((x,y),r*i,color=None,fill=c(col),fill_opacity=.025)
    for dx,dy in [(0,r*4),(r*3,0)]:
        p.draw_line((x-dx,y-dy),(x+dx,y+dy),color=c(col),width=.65)
    dot(x,y,r,col)
    dot(x,y,r*.54,'FFFFFF')
def page(n,tag,dark=False):
    global p,fg,bg,accent
    p=doc.new_page(width=595,height=842)
    fg,bg,accent=(paper,navy,blue) if dark else (navy,paper,'9A4024')
    rect(0,0,595,842,bg)
    if dark:
        for i in range(340):
            dot(rng.uniform(3,592),rng.uniform(75,765),rng.uniform(.1,.73),rng.choice(['495B79','63779A','A7B2CD']))
    txt(42,45,'ЗВЁЗДНЫЙ АТЛАС    /    ОРИОН',11,'consola',accent)
    txt(385,45,tag,11,'consola',accent)
    for y in [62,783]:rect(42,y,511,.55,accent)
    txt(42,810,'ПУТЕВОДИТЕЛЬ ПО ЗИМНЕМУ НЕБУ',10,'consola',fg)
    txt(505,810,f'{n:02d} / 08',11,'consola',fg)
def para(y,t):
    for i,s in enumerate(t.split('|')):txt(42,y+24*i,s,15,'georgia',fg)
def scan():
    pix=p.get_pixmap(matrix=f.Matrix(3,3))
    doc.delete_page(-1)
    q=doc.new_page(width=595,height=842)
    q.insert_image(q.rect,stream=pix.tobytes('png'))
page(1,'КАРТА СОЗВЕЗДИЯ',True)
txt(40,133,'Звёзды Ориона',52,'georgiab',paper)
txt(43,171,'Как по оттенку света узнать температуру далёкой звезды',16,'arial',blue)
a,b,d,e,g,h,j=(180,282),(377,298),(253,462),(295,443),(337,423),(214,622),(415,597)
for pts in [[a,b,g,e,d,a],[d,h,j,g]]:
    p.draw_polyline(pts,color=c('667D9F'),width=.9)
for point in [b,d,e,g,h]:star(*point,3,blue)
star(*a,6,gold)
star(*j,6,blue)
for x,y,t,col in [(65,260,'Бетельгейзе',gold),(395,284,'Беллатрикс',paper),(368,440,'Пояс Ориона',paper),(143,649,'Саиф',paper),(437,625,'Ригель',blue)]:
    txt(x,y,t,14,'arialbd',col)
for y in [492,512,532]:star(293,y,1.6,blue)
txt(310,518,'Меч',12,'arial',paper)
para(710,'Найдите три звезды в ряд. Теперь переведите взгляд с рыжей|звезды слева вверху на голубую справа внизу. Какая горячее?')
txt(43,766,'Схема для наблюдателя в Северном полушарии. Север вверху.',10,'arial',blue)
page(2,'ЦВЕТ И ТЕМПЕРАТУРА')
txt(40,132,'Голубой горячее',39,'georgiab',navy)
para(185,'Представьте раскалённую нить. При нагревании её свечение|меняется от красного к белому. У звёзд похожая закономерность.|Чем горячее поверхность, тем больше в свете доля синего.')
rect(42,278,511,164,navy)
for x,cl,name in [(130,gold,'Бетельгейзе'),(297,'FFF4DC','Солнце'),(464,blue,'Ригель')]:
    star(x,343,9,cl)
    txt(x-fonts['arialbd'].text_length(name,fontsize=15)/2,411,name,15,'arialbd',cl)
txt(42,469,'От прохладной поверхности к горячей. Размеры показаны условно.',11,'arial',navy)
para(531,'Бетельгейзе — красный сверхгигант. Её поверхность холоднее|солнечной, но огромная площадь позволяет звезде излучать|гораздо больше энергии, чем Солнце.')
para(646,'Ригель — голубой сверхгигант. Из этой тройки его поверхность|самая горячая. Солнце с температурой поверхности около|5 800 кельвинов занимает промежуточное положение.')
scan()
page(3,'НАБЛЮДЕНИЕ В БИНОКЛЬ')
txt(40,132,'Где рождаются звёзды',36,'georgiab',navy)
para(189,'Под поясом Ориона висит короткая цепочка светлых точек.|Это меч Ориона. В середине цепочки видна размытая искра.|Наведите на неё бинокль и сравните с соседними звёздами.')
rect(42,271,511,203,navy)
for i in range(470):
    x=rng.gauss(294,51)
    y=rng.gauss(373,17)+20*sin(x/28)
    p.draw_circle((x,y),rng.uniform(3,19),color=None,fill=c(rng.choice(['CA80AF','6A96CA'])),fill_opacity=.058)
for x,y in [(100,321),(425,356),(501,436),(161,400),(367,309),(278,370),(303,378),(291,380),(294,364)]:
    star(x,y,2,blue)
txt(58,456,'M42    /    СХЕМАТИЧЕСКИЙ ВИД',10,'consola',paper)
para(530,'Вместо одной точки вы увидите светлое облако. Это туманность|Ориона, или М42. Она находится примерно в 1 300 световых|годах от Земли. В её газе и пыли формируются тысячи звёзд.')
para(648,'Под действием гравитации плотные участки облака сжимаются.|В центре каждого такого сгустка вещество разогревается.|Так начинается жизнь протозвезды.')
scan()
page(4,'РАССТОЯНИЯ',True)
txt(40,132,'Небо в прошлом',40,'georgiab',paper)
para(191,'Мы видим Ригель таким, каким он был примерно 860 лет назад.|Свет туманности Ориона летит до нас ещё дольше. На одной|карте соседствуют два разных момента истории.')
for y,x,name,dist in [(337,361,'Ригель','860 световых лет'),(465,523,'Туманность Ориона','1 300 световых лет')]:
    txt(43,y-31,name,17,'arialbd',paper)
    rect(45,y,x-45,1,blue)
    dot(45,y,3,paper)
    star(x,y,4,gold)
    txt(44,y+30,dist,14,'consola',blue)
para(568,'Разница составляет около 440 лет. Если бы оба объекта дали|вспышку одновременно, сигнал от Ригеля пришёл бы первым.|А вспышку туманности увидели бы уже наши потомки.')
txt(43,692,'ИСТОЧНИКИ    /    NASA SCIENCE',11,'consola',blue)
for y,title,url in [(721,"Orion’s Star Colors","image-article/apod-1996-december-02-orions-star-colors/"),(749,"Discovering the Universe Through the Constellation Orion","universe/stories/quick-reads/discovering-the-universe-through-the-constellation-orion/")]:
    txt(43,y,title,13,'arial',paper)
    p.insert_link(dict(kind=f.LINK_URI,from_=None,uri='https://science.nasa.gov/'+url,**{'from':f.Rect(42,y-16,510,y+4)}))
page(5,'ЭВОЛЮЦИЯ ЗВЁЗД')
txt(40,132,'Две судьбы звезды',39,'georgiab',navy)
para(185,'Когда в ядре протозвезды начинается синтез гелия|из водорода, звезда вступает в самый долгий этап жизни.|Дальнейшая судьба одиночной звезды зависит от её массы.')
for x,w,title,labels,color in [
    (42,247,'Звезда вроде Солнца',('Красный гигант','Сброс внешних слоёв','Белый карлик'),gold),
    (306,247,'Массивная звезда',('Сверхгигант','Коллапс ядра','Нейтронная звезда', 'или чёрная дыра'),blue),
]:
    rect(x,283,w,232,navy)
    txt(x+17,316,title,15,'arialbd',color)
    rect(x+23,348,1,118,color)
    for i,label in enumerate(labels):
        y=355+i*45 if i<3 else 464
        if i<3:
            dot(x+23,y-5,3,color)
        txt(x+36,y,label,14,'arial',paper)
para(568,'Солнце раздуется до красного гиганта и сбросит внешние|слои. От него останется горячее плотное ядро — белый карлик.')
para(646,'У массивной звезды ядро может обрушиться под действием|собственной гравитации. Такой коллапс часто сопровождается|взрывом сверхновой.')
txt(42,745,'Подробнее о жизни звёзд — NASA Science',11,'arial',navy)
p.insert_link({'kind':f.LINK_URI,'from':f.Rect(42,731,279,751),
               'uri':'https://science.nasa.gov/mission/webb/star-lifecycle/'})

page(6,'ДНЕВНИК НАБЛЮДЕНИЙ')
txt(40,132,'Почему Бетельгейзе потускнела',28,'georgiab',navy)
para(185,'В конце 2019 года Бетельгейзе начала заметно тускнеть.|В начале 2020 года привычное рыжее плечо Ориона выглядело|гораздо слабее. Через несколько месяцев блеск восстановился.')
rect(42,278,511,182,navy)
for x,label in [(130,'Выброс вещества'),(298,'Остывание'),(465,'Пылевое облако')]:
    star(x,343,9,gold)
    txt(x-fonts['arial'].text_length(label,fontsize=13)/2,422,label,13,'arial',paper)
for x,y,r in [(146,341,3),(153,346,2),(309,339,5),(315,346,3),(465,339,8),(472,345,6),(459,348,5)]:
    dot(x,y,r,'8B695D')
para(518,'По данным телескопа «Хаббл», звезда выбросила вещество.|Оно остыло, образовав облако пыли. Облако заслонило часть|звёздного диска и ослабило свет, доходящий до Земли.')
para(636,'В ясную ночь сравните блеск Бетельгейзе и Ригеля. Запишите|дату и повторите наблюдение через несколько недель. Так|можно вести свой дневник переменной звезды.')
txt(42,746,'Источник — наблюдения телескопа «Хаббл», NASA Science',11,'arial',navy)
scan()
p = doc[-1]
p.insert_link({'kind':f.LINK_URI,'from':f.Rect(42,731,370,752),
               'uri':'https://science.nasa.gov/missions/hubble/hubble-sees-red-supergiant-star-betelgeuse-slowly-recovering-after-blowing-its-top/'})
page(7,'СПЕКТРОСКОПИЯ')
txt(40,132,'Из чего сделана звезда',36,'georgiab',navy)
para(185,'Если разложить свет звезды по длинам волн, в цветной полосе|появятся тёмные линии. На этих участках атомы в атмосфере|звезды поглотили часть света.')
rect(42,280,511,198,navy)
txt(57,308,'ЛИНИИ ВОДОРОДА   /   СХЕМАТИЧЕСКИЙ СПЕКТР',11,'consola',paper)
for i in range(480):
    rgb = hsv_to_rgb(.76 * (1 - i/479), .72, .94)
    color = ''.join(f'{round(value * 255):02X}' for value in rgb)
    rect(57+i,337,1,55,color)
for wavelength, label in [(434,'434 нм'), (486,'486 нм'), (656,'656 нм')]:
    x = 57+(wavelength-400)*480/280
    rect(x-1.6,337,3.2,55,navy)
    txt(x-20,420,label,11,'consola',paper)
txt(57,453,'Длина волны увеличивается слева направо',11,'arial',paper)
para(537,'У каждого элемента свой набор линий. Например, красная|линия водорода H-альфа расположена около 656 нанометров.|Узнать элемент помогает совпадение сразу нескольких линий.')
para(655,'Так астрономы определяют, какие элементы присутствуют|в атмосфере звезды, по свету, который доходит до телескопа.')
txt(42,746,'Источник — введение в спектроскопию NASA Science',11,'arial',navy)
scan()
p = doc[-1]
p.insert_link({'kind':f.LINK_URI,'from':f.Rect(42,731,340,752),
               'uri':'https://science.nasa.gov/mission/webb/science-overview/science-explainers/spectroscopy-101-how-absorption-and-emission-spectra-work/'})

page(8,'ЗВЁЗДНЫЙ ПАРАЛЛАКС',True)
txt(40,132,'Как измеряют расстояния',34,'georgiab',paper)
para(184,'Вытяните руку и посмотрите на палец сначала одним глазом,|затем другим. Палец смещается на фоне комнаты. Такой же|эффект виден у близкой звезды, когда Земля движется по орбите.')
rect(42,267,511,261,'162544')
p.draw_oval(f.Rect(188,435,408,487),color=c('667D9F'),width=.8)
for x1,x2,color in [(188,450,gold),(408,146,blue)]:
    p.draw_line((x1,461),(x2,303),color=c(color),width=.9)
    dot(x1,461,4,color)
    dot(x2,303,2.4,color)
for x in [125,226,376,477]:
    dot(x,303,1.3,paper)
star(298,395,4,paper)
dot(298,461,7,gold)
txt(62,290,'ДАЛЁКИЕ ФОНОВЫЕ ЗВЁЗДЫ',10,'consola',paper)
txt(318,392,'Близкая звезда',12,'arial',paper)
txt(68,498,'Первое наблюдение',11,'arial',gold)
txt(387,498,'Через полгода',11,'arial',blue)
txt(238,515,'Схема без масштаба',10,'arial',paper)
para(584,'Чем дальше звезда, тем меньше её видимое смещение.|С противоположных сторон орбиты можно измерить|максимальное угловое смещение. Его половина — параллакс.')
para(672,'Если параллакс равен 0,1 угловой секунды, расстояние|составляет 10 парсеков, или около 32,6 светового года.')
txt(42,746,'Подробнее об измерениях Gaia — ESA',11,'arial',blue)
p.insert_link({'kind':f.LINK_URI,'from':f.Rect(42,731,263,752),
               'uri':'https://www.esa.int/articles/about-us/directorates/science/gaia/cosmic-distances'})
doc.set_metadata({'title':'Звёзды Ориона','subject':'Иллюстрированный путеводитель по звёздам и туманности Ориона'})
doc.subset_fonts()
DOCUMENTS.mkdir(parents=True, exist_ok=True)
doc.save(DOCUMENTS / 'stars.pdf',garbage=4,deflate=True)
