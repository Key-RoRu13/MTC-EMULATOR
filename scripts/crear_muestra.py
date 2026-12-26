"""Genera datos/muestra.json y sus señales SVG. Preguntas propias, NO oficiales.
En cada pregunta la primera opción es la correcta; el orden se mezcla al generar."""
import json, random
from pathlib import Path
R = Path(__file__).resolve().parent.parent
IMG = R / "datos/img/muestra"
def svg(n, cuerpo):
    (IMG / f"{n}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" font-family="Arial,sans-serif" font-weight="700" text-anchor="middle">{cuerpo}</svg>\n', encoding="utf-8")
def rombo(c, fondo="#ffc91f"):
    return f'<rect x="38" y="38" width="124" height="124" rx="10" transform="rotate(45 100 100)" fill="{fondo}" stroke="#111" stroke-width="5"/>' + c
def aro(c, barra=True):
    b = '<path d="M46 46 154 154" stroke="#c8102e" stroke-width="15"/>' if barra else ""
    return f'<circle cx="100" cy="100" r="80" fill="#fff" stroke="#c8102e" stroke-width="16"/>{c}{b}'
T = 'fill="none" stroke="#111" stroke-width="13"'
svg("pare", '<path d="M65 15h70l50 50v70l-50 50H65l-50-50V65z" fill="#c8102e" stroke="#fff" stroke-width="4"/><text x="100" y="117" font-size="49" fill="#fff">PARE</text>')
svg("ceda", '<path d="M14 26h172L100 178z" fill="#fff" stroke="#c8102e" stroke-width="20" stroke-linejoin="round"/>')
svg("no-izquierda", aro(f'<path d="M122 146V92H82" {T}/><path d="M86 68v48L54 92z" fill="#111"/>'))
svg("no-u", aro(f'<path d="M126 146V88a25 25 0 0 0-50 0v24" {T}/><path d="M52 110h48l-24 32z" fill="#111"/>'))
svg("no-estacionar", aro('<text x="100" y="137" font-size="104" fill="#111">E</text>'))
svg("max-50", aro('<text x="100" y="128" font-size="80" fill="#111">50</text>', False))
svg("curva", rombo(f'<path d="M80 148v-34c0-22 12-32 34-32" {T}/><path d="M110 58v48l32-24z" fill="#111"/>'))
svg("semaforo", rombo('<rect x="78" y="50" width="44" height="100" rx="8" fill="#111"/><circle cx="100" cy="70" r="12" fill="#e02020"/><circle cx="100" cy="100" r="12" fill="#ffc91f"/><circle cx="100" cy="130" r="12" fill="#1fa050"/>'))
svg("cruce", rombo('<path d="M100 50v100M50 100h100" stroke="#111" stroke-width="17"/>'))
svg("resalto", rombo('<path d="M44 118h28c12 0 14-30 28-30s16 30 28 30h28v13H44z" fill="#111"/>'))
svg("doble", rombo('<path d="M80 146V82M120 54v64" stroke="#111" stroke-width="13"/><path d="M58 86h44L80 54zM98 114h44l-22 32z" fill="#111"/>'))
svg("peatones", rombo('<circle cx="103" cy="58" r="10" fill="#111"/><path d="M102 74v34l18 34M102 106l-18 36M102 80l-22 18M102 80l22 16" fill="none" stroke="#111" stroke-width="11" stroke-linecap="round"/>'))
svg("obras", rombo('<circle cx="92" cy="62" r="10" fill="#111"/><path d="M90 78l-6 32 16 34M84 110l-18 32M90 82l28 22M76 92l58 44" fill="none" stroke="#111" stroke-width="10" stroke-linecap="round"/><path d="M118 146c4-20 34-20 38 0z" fill="#111"/>', "#ff8a1f"))
svg("hospital", '<rect x="25" y="15" width="150" height="170" rx="12" fill="#0b57a4"/><rect x="50" y="45" width="100" height="110" fill="#fff"/><text x="100" y="133" font-size="92" fill="#0b57a4">H</text>')
svg("tren", '<g stroke="#111" stroke-width="3" fill="#fff"><rect x="8" y="84" width="184" height="32" transform="rotate(38 100 100)"/><rect x="8" y="84" width="184" height="32" transform="rotate(-38 100 100)"/></g>')

S, M, C, V, D, E = "Señales de tránsito", "Semáforos y marcas viales", "Circulación y preferencia de paso", "Velocidad", "Documentos, seguro y alcohol", "Emergencias y mecánica"
P = [
(S,"¿Qué debes hacer ante esta señal?","pare",["Detenerte por completo y continuar solo cuando sea seguro","Reducir la velocidad y seguir sin detenerte","Detenerte solo si ves a un policía","Tocar la bocina y avanzar"],"PARE exige detención total, aunque no veas venir a nadie."),
(S,"¿Qué indica esta señal?","ceda",["Debes ceder el paso a quienes circulan por la otra vía","Tienes preferencia de paso","Debes detenerte siempre, haya o no vehículos","La vía termina más adelante"],"Es ceda el paso: reduces y, si hace falta, te detienes para dejar pasar."),
(S,"¿Qué prohíbe esta señal?","no-izquierda",["Voltear a la izquierda","Voltear a la derecha","Adelantar por la izquierda","Estacionar en el lado izquierdo"],"La flecha muestra la maniobra y la barra roja la prohíbe."),
(S,"¿Qué prohíbe esta señal?","no-u",["Voltear en U","Seguir de frente","Retroceder para estacionar","Circular por una rotonda"],"No puedes dar la vuelta para tomar el sentido contrario."),
(S,"¿Qué prohíbe esta señal?","no-estacionar",["Estacionar","Entrar con equipaje","Circular en sentido este","Usar la vía a los escolares"],"La E tachada corresponde a prohibido estacionar."),
(S,"¿Qué significa esta señal?","max-50",["La velocidad máxima permitida es 50 km/h","La velocidad mínima permitida es 50 km/h","Faltan 50 km para la próxima ciudad","Debes guardar 50 m de distancia"],"El círculo con borde rojo indica un límite máximo."),
(S,"¿Qué te advierte esta señal?","curva",["Una curva a la derecha más adelante","Que es obligatorio voltear a la derecha","Que el carril derecho está cerrado","Un estacionamiento a la derecha"],"El rombo amarillo previene. No obliga a voltear: te pide bajar la velocidad."),
(S,"¿Qué te advierte esta señal?","semaforo",["Que hay un semáforo más adelante","Que el semáforo está malogrado","Que debes detenerte en ese punto","Que hay un control policial"],"Es una señal preventiva: prepárate para detenerte."),
(S,"¿Qué te advierte esta señal?","cruce",["Una intersección de vías","Un hospital cercano","Un cementerio","El fin de la carretera"],"El símbolo representa dos vías que se cruzan."),
(S,"¿Qué te advierte esta señal?","resalto",["Un resalto o rompemuelle en la vía","Un puente angosto","Una zona de derrumbes","Una pendiente peligrosa"],"Reduce antes de llegar para no perder el control."),
(S,"¿Qué te advierte esta señal?","doble",["Que la vía tiene tránsito en ambos sentidos","Que puedes adelantar por ambos lados","Que la vía se divide en dos carreteras","Que es obligatorio cambiar de carril"],"Mantén tu derecha: vienen vehículos de frente."),
(S,"¿Qué debes hacer al ver esta señal?","peatones",["Reducir la velocidad y estar listo para ceder el paso a peatones","Acelerar para pasar antes que los peatones","Tocar la bocina hasta pasar","Estacionar para esperar pasajeros"],"Advierte presencia o cruce de peatones."),
(S,"¿Qué indican las señales de color naranja como esta?","obras",["Trabajos temporales en la vía","Una zona turística","Un servicio de auxilio mecánico","Una vía exclusiva para maquinaria"],"El naranja se usa para obras y situaciones temporales."),
(S,"¿Qué tipo de señal es esta?","hospital",["Informativa: indica un hospital","Reguladora: prohíbe el ingreso","Preventiva: advierte un helipuerto","De obras: anuncia un desvío"],"Las señales azules de servicio informan; no ordenan ni prohíben."),
(S,"Esta cruz junto a la vía señala:","tren",["Un cruce a nivel con una línea férrea","Una vía cerrada","Un cruce de peatones","Una zona de accidentes"],"Detente, mira y escucha. El tren tiene preferencia y no puede frenar en corto."),
(M,"En una vía de doble sentido, la línea central amarilla continua significa que:",None,["No debes cruzarla para adelantar","Puedes cruzarla para adelantar si tocas la bocina","Separa carriles del mismo sentido","Marca un lugar para estacionar"],"La línea continua prohíbe cruzar; la amarilla separa sentidos opuestos."),
(M,"Una línea central amarilla discontinua te permite:",None,["Cruzarla para adelantar si es seguro","Circular siempre por el carril contrario","Estacionar sobre ella","Exceder el límite de velocidad al adelantar"],"Permite la maniobra, pero solo con visibilidad y espacio suficientes."),
(M,"¿Qué separan las líneas blancas discontinuas entre carriles?",None,["Carriles que van en el mismo sentido","Carriles de sentidos opuestos","La calzada de la vereda","La ciclovía del jardín"],"Blanco: mismo sentido. Amarillo: sentidos opuestos."),
(M,"¿Dónde debes detenerte cuando hay una línea de parada?",None,["Antes de la línea","Sobre el paso de peatones","Después de cruzar la línea","En el centro de la intersección"],"Así dejas libre el cruce para los peatones."),
(M,"El semáforo cambia a ámbar cuando te acercas. ¿Qué haces?",None,["Te detienes, salvo que ya no puedas hacerlo con seguridad","Aceleras para ganar al rojo","Tocas la bocina y continúas","Retrocedes unos metros"],"El ámbar previene el rojo; no es una invitación a acelerar."),
(M,"Una luz roja intermitente equivale a:",None,["Una señal de PARE","Una señal de ceda el paso","Luz verde con precaución","Un semáforo apagado que debes ignorar"],"Detente por completo y avanza solo cuando sea seguro."),
(M,"Ante una luz ámbar intermitente debes:",None,["Avanzar con precaución","Detenerte hasta que cambie a verde","Dar la vuelta en U","Acelerar"],"Indica que debes extremar la precaución al cruzar."),
(M,"Tienes luz verde, pero la intersección está congestionada. ¿Qué haces?",None,["Esperas antes del cruce hasta tener espacio para pasar","Entras porque tienes luz verde","Avanzas por la vereda","Tocas la bocina para que te abran paso"],"Aun con verde, no debes bloquear la intersección."),
(M,"Un policía de tránsito te indica avanzar y el semáforo está en rojo. ¿A quién obedeces?",None,["Al policía","Al semáforo","A los demás conductores","A nadie: esperas a que coincidan"],"Las indicaciones del policía asignado al tránsito prevalecen."),
(M,"El policía de tránsito está de frente o de espaldas a ti. ¿Qué significa?",None,["Debes detenerte","Puedes avanzar","Debes voltear a la derecha","Debes acelerar"],"De frente o de espaldas: detente. De perfil: puedes continuar."),
(C,"Dos vehículos llegan al mismo tiempo a un cruce sin señales. ¿Quién pasa primero?",None,["El que se aproxima por la derecha del otro","El más grande","El que toca primero la bocina","El que va más rápido"],"Ante llegada simultánea, cedes a quien está a tu derecha."),
(C,"En una rotonda sin señalización, ¿quién tiene preferencia?",None,["El vehículo que ya circula dentro","El vehículo que va a ingresar","El vehículo más pesado","El vehículo más veloz"],"Quien ingresa cede el paso a quien ya está circulando."),
(C,"Vas a voltear a la izquierda y viene un vehículo de frente que sigue recto. ¿Qué haces?",None,["Le cedes el paso","Volteas primero porque encendiste la direccional","Le haces cambio de luces y pasas","Aceleras para completar el giro"],"El giro a la izquierda cruza su trayectoria, por eso esperas."),
(C,"Se acerca una ambulancia con sirena y luces encendidas. ¿Qué haces?",None,["Le dejas libre el paso, orillándote con seguridad","La sigues de cerca para avanzar más rápido","Mantienes tu carril y velocidad","Frenas de golpe donde estés"],"Facilita el paso sin crear otro riesgo."),
(C,"Un peatón está cruzando por el paso peatonal. ¿Qué haces?",None,["Te detienes y esperas a que termine de cruzar","Lo esquivas por el otro carril","Tocas la bocina para que se apure","Pasas si aún está lejos de tu carril"],"Quien cruza por el paso peatonal tiene preferencia."),
(C,"Sales de un garaje hacia la calle. ¿Quién tiene preferencia?",None,["Los peatones y los vehículos que circulan por la vía","Tú, porque estás saliendo","El primero que avance","Solo los vehículos, no los peatones"],"Quien se incorpora a la vía cede el paso."),
(C,"Como regla general, ¿por qué lado se adelanta?",None,["Por la izquierda","Por la derecha","Por la berma","Por cualquier lado"],"Luego regresas a tu carril cuando ves completo al vehículo que adelantaste."),
(C,"¿En cuál de estos lugares no debes adelantar?",None,["En una curva sin visibilidad","En un tramo recto con línea discontinua y visibilidad","En una vía despejada con dos carriles por sentido","En un tramo donde la señalización lo permite"],"Sin visibilidad no sabes si viene otro vehículo de frente."),
(C,"¿Cuándo debes encender la luz direccional?",None,["Antes de girar o cambiar de carril, con anticipación","Mientras terminas la maniobra","Solo de noche","Solo si hay un policía"],"Avisar antes da tiempo de reaccionar a los demás."),
(C,"¿Dónde está prohibido estacionar?",None,["Frente a la entrada de un garaje","En un espacio marcado para estacionar","En una playa de estacionamiento","En un lugar donde una señal lo permite"],"Bloquearías la entrada y salida de otros vehículos."),
(C,"¿Quiénes deben usar cinturón de seguridad en un auto?",None,["El conductor y todos los pasajeros","Solo el conductor","Solo quienes van adelante","Solo quienes viajan por carretera"],"Protege en todos los asientos y en cualquier recorrido."),
(C,"Recibes una llamada mientras conduces. ¿Qué es lo correcto?",None,["Detenerte en un lugar seguro y permitido antes de usar el celular","Contestar con una mano","Contestar solo si vas despacio","Escribir un mensaje en el semáforo"],"Usar el celular en la mano distrae y es una infracción."),
(V,"En zona urbana, ¿cuál es la velocidad máxima en calles y jirones?",None,["30 km/h","40 km/h","50 km/h","60 km/h"],"El D.S. 025-2021-MTC la redujo de 40 a 30 km/h."),
(V,"En zona urbana, ¿cuál es la velocidad máxima en avenidas?",None,["50 km/h","60 km/h","70 km/h","40 km/h"],"El D.S. 025-2021-MTC la redujo de 60 a 50 km/h."),
(V,"¿Cuál es la velocidad máxima frente a una zona escolar?",None,["30 km/h","45 km/h","50 km/h","60 km/h"],"Se aplica el límite de 30 km/h por la presencia de escolares."),
(V,"Llueve fuerte y hay poca visibilidad. ¿A qué velocidad conduces?",None,["A una menor que el límite, según las condiciones","Siempre al límite máximo","A la misma que los demás","Más rápido, para salir pronto de la lluvia"],"El límite es para condiciones normales. Con lluvia, reduces."),
(V,"¿Para qué sirve guardar distancia con el vehículo de adelante?",None,["Para tener tiempo y espacio de frenar","Para ahorrar combustible solamente","Para que otros puedan estacionar","Para ver mejor las placas"],"A mayor velocidad o con piso mojado, necesitas más distancia."),
(D,"¿Qué cubre el SOAT?",None,["Lesiones y muerte de ocupantes y terceros en un accidente","Los daños del vehículo","El robo del vehículo","Las multas de tránsito"],"Cubre a las personas, no los daños materiales."),
(D,"Al volante de un auto particular, ¿desde qué nivel de alcohol en la sangre se comete delito?",None,["Más de 0.5 gramos por litro","Más de 1 gramo por litro","Más de 1.5 gramos por litro","Más de 2 gramos por litro"],"Para transporte público o de carga el tope es menor: 0.25 g/l. Si bebiste, no manejes."),
(D,"¿Qué comprueba la inspección técnica vehicular?",None,["Que el vehículo esté en condiciones de circular con seguridad","Que el conductor sepa manejar","Que no tenga multas pendientes","Que el seguro cubra robos"],"Revisa el estado del vehículo: frenos, luces, emisiones y otros sistemas."),
(D,"Un policía de tránsito te pide tus documentos. ¿Qué haces?",None,["Te detienes en un lugar seguro y los muestras","Continúas si tienes prisa","Le ofreces dinero para seguir","Muestras solo una foto del auto"],"Estás obligado a acatar la intervención. Ofrecer dinero es delito."),
(E,"Hay un herido en un accidente, consciente y sin peligro inmediato. ¿Qué haces?",None,["No lo mueves, señalizas la zona y pides ayuda","Lo sientas y le das agua","Lo llevas de inmediato en tu auto","Le quitas el casco o la ropa"],"Moverlo puede agravar una lesión de columna. SAMU: 106. Bomberos: 116."),
(E,"Un herido sangra mucho del brazo. ¿Cuál es la primera medida?",None,["Presionar la herida con una tela limpia","Echar alcohol dentro de la herida","Pedirle que camine","Esperar a que pare solo"],"Haz presión directa y constante mientras llega la ayuda."),
(E,"Al pisar un charco, el auto patina y no responde al timón. ¿Qué haces?",None,["Sueltas el acelerador y evitas frenar o girar bruscamente","Frenas a fondo","Giras rápido hacia un lado","Aceleras para salir"],"Al perder velocidad, las llantas recuperan el contacto con el piso."),
(E,"Se enciende la luz roja de presión de aceite mientras manejas. ¿Qué haces?",None,["Te detienes en un lugar seguro y apagas el motor","Sigues hasta llegar a casa","Aceleras para que se apague","Enciendes el aire acondicionado"],"Sin presión de aceite el motor puede dañarse en poco tiempo."),
(E,"El motor se recalentó. ¿Qué no debes hacer?",None,["Abrir la tapa del radiador con el motor caliente","Detenerte en un lugar seguro","Apagar el motor","Esperar a que se enfríe"],"El líquido sale a presión y puede causarte quemaduras graves."),
(E,"Una llanta gastada en ambos bordes y no en el centro suele indicar:",None,["Falta de presión de aire","Exceso de presión de aire","Frenos nuevos","Batería descargada"],"Con poca presión, el peso se apoya en los bordes."),
(E,"De noche, un vehículo viene de frente. ¿Qué luces usas?",None,["Luces bajas","Luces altas","Solo luces de estacionamiento","Ninguna, para no molestar"],"Las luces altas encandilan al otro conductor."),
]
rnd = random.Random(7); out = []
for i, (t, p, im, o, x) in enumerate(P, 1):
    ops = o[:]; rnd.shuffle(ops)
    q = dict(id=i, tema=t, pregunta=p, opciones=ops, correcta=ops.index(o[0]), explicacion=x)
    if im: q["imagen"] = f"datos/img/muestra/{im}.svg"
    out.append(q)
(R/"datos/muestra.json").write_text(json.dumps(dict(categoria="Muestra", oficial=False, preguntas=out), ensure_ascii=False, indent=1), encoding="utf-8")
print(len(out), "preguntas de muestra")
