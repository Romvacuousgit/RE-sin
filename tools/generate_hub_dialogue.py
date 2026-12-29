#!/usr/bin/env python3
"""Generate campaign dialogue XML and ENG/RUS strings from the reviewed flow.

Spoken English comes from flow.json. Russian is a matching translation of the
same lines. Runtime placeholders stay in the string tables and are filled by
script_text functors.
"""

from __future__ import annotations

import json
import xml.sax.saxutils as xml
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FLOW_CANDIDATES = [
    Path("/home/ubuntu/.cursor/projects/agent-repos-RE-sin/uploads/flow_07b6.json"),
    ROOT / "tools" / "flow.json",
]
VANILLA_DIALOGS = Path(
    "/home/ubuntu/.cursor/projects/agent-repos-RE-sin/agent-tools/4cfa9976-7536-4446-8f27-c4321719f376.txt"
)

# Russian translations keyed by flow text id. Spoken lines only.
RUS = {
    "0": "Подойди ближе, брат. Ты должен кое-что получить, прежде чем начнёшь своё служение.",
    "1": "Я ответил на твой зов, Отец. Как мне служить?",
    "2": "Ты должен внести свою долю, как и все наши братья. Мастера дали нам цель. Через наше служение человечество может понять Зону и спастись от собственной разрушительной природы.\n\nНо сначала ты должен встретить тех, кто поможет тебе нести это служение.\n\nНаши братья в Госпитале помогут тебе подготовиться.\n\nПоговори со Стрибогом. Он снабжает наших крестоносцев оружием, боеприпасами и провизией. Он также может дать тебе работу, когда ты будешь готов служить.\n\nТы также должен встретить Дажьбога. Он служил Мастерам инженером ещё до создания Зоны. Он помогал собирать почтенные Генераторы, а теперь поддерживает снаряжение наших братьев.\n\nВстреть Кормобога, нашего повара. Он кормит наших братьев.\n\nТы также должен встретить Лекобога, нашего медика. Он лечит раны наших братьев.\n\nСкажи им, что я тебя послал.",
    "3": "Где мне найти наших братьев?",
    "4": "Ты найдёшь всех четверых в Госпитале. Их места отмечены на твоём КПК.",
    "5": "Я пойду к ним, Отец.",
    "6": "Иди, брат. Дай им знать о себе и узнай, как ты можешь служить.",
    "7": "Что ты доверишь мне?",
    "8": "Это Цикатрикс. Держи его при себе, брат. Он поможет сохранить твою жизнь, пока ты исполняешь волю Мастеров.\n\nПомести его на пояс артефактов, и его поле защитит тебя от большей части урона от пуль. Каждый удар ослабляет поле.\n\nКогда его сила иссякнет, ему нужно восстановиться. Если поле полностью рухнуло, ты должен дать ему полностью восстановиться, прежде чем снова им пользоваться.\n\nПомни о его пределах. Дары Зоны нужно использовать мудро.",
    "9": "Я принимаю этот дар, Отец.",
    "10": "Возьми его, брат. В нём ещё нет силы. Держи его на поясе, пока он не восстановится.\n\nПусть он хранит тебя на службе Зоне.",
    "11": "Мне нужно больше времени.",
    "12": "Тогда возвращайся, когда будешь готов принять его.",
    "13": "Я ещё не готов, Отец.",
    "14": "Тогда возвращайся, когда будешь готов, брат.",
    "15": "Ты готов теперь, брат?",
    "16": "Я готов, Отец.",
    "17": "Подойди, брат. Я позабочусь, чтобы ты мог хорошо служить Зоне.",
    "18": "Наш Отец послал меня дать знать о себе.",
    "20": "Что я могу сделать, чтобы служить нашему делу?",
    "22": "Дай мне поручение, брат.",
    "50": "В Зоне есть больше, чем кажется на первый взгляд.",
    "51": "Наш Отец велел мне найти тебя, брат.",
    "52": "Тогда входи, брат. Дай мне взглянуть, что ты несёшь.\n\nЯ помогаю нашим крестоносцам держать снаряжение в порядке, чтобы они могли исполнять волю Мастеров. Приходи ко мне, когда твоему понадобится внимание. Ты должен беречь то, что тебе дано, если хочешь, чтобы оно служило тебе хорошо.\n\nИ если найдёшь подходящие инструменты за нашими стенами, принеси их сюда. С лучшими инструментами я смогу сделать больше для наших братьев.",
    "53": "Наш Отец сказал, что ты помогал собирать почтенные Генераторы.",
    "54": "Я навсегда остаюсь лишь смиренным слугой. Знаешь, брат, я работал инженером у Мастеров ещё до создания Зоны. Я был одним из многих, кто собирал почтенные Генераторы, без какой-либо власти, и играл небольшую, но важную роль в создании Зоны. Когда Мастера вознеслись в Вырай и наш Отец, Чернобог, был отпущен исполнять их волю, он принял меня в ряды новорождённого Греха в признание моей роли в миссии и механических навыков. Теперь я непрестанно тружусь, чтобы держать снаряжение наших крестоносцев в удовлетворительном состоянии, дабы и они могли исполнять волю Мастеров.",
    "55": "Спасибо, брат. Пусть твоё служение продолжается.",
    "56": "Есть ли у Мастеров поручение для меня?",
    "99": "Входи, брат. Немного еды и питья вернут тебе силы.",
    "104": "Подойди ближе, брат. Скажи, где болит.",
    "109": "Не думаю. Ты должен мне деньги, помнишь? Лучше скорее верни долг.",
    "139": "Я ещё не готов.",
    "141": "Брат, что у тебя сегодня есть поесть и выпить? [Trade]",
    "142": "Брат Кормо, есть ли у тебя какая-нибудь информация для меня?",
    "143": "Эй, Корм, знаешь ли ты скрытые маршруты, о которых я мог бы тебе заплатить?",
    "144": "Хорошо, Кормо. Вот деньги.",
    "145": "Эй, Кормо, я подобрал несколько КПК. Хочешь взглянуть?",
    "146": "Они все твои, брат.",
    "147": "Всё равно спасибо. Пожалуй, пока оставлю их себе.",
    "151": "Эй, брат Кормо, есть ли какая-нибудь работёнка, на которой я мог бы заработать?",
    "152": "Конечно. Я займусь этим для тебя.",
    "153": "Эй, Кормо! Та работа, что ты мне дал, сделана.",
    "154": "Спасибо, брат. Всегда приятно с тобой говорить.",
    "155": "Прости, Корм. Я не смог закончить ту работу, что ты мне дал.",
    "156": "Да, давай отменим. Прости за это.",
    "157": "Вообще-то неважно. Я продолжу.",
    "158": "Эй, брат Кормо, у меня туговато с деньгами. Не мог бы ты одолжить немного?",
    "159": "Спасибо, Кормо. Это очень помогает.",
    "160": "Спасибо за предложение, брат. Пока откажусь.",
    "161": "О, Кормо, я хотел поговорить о деньгах, которые тебе должен.",
    "162": "Вот, держи. Спасибо, что выручил, брат.",
    "163": "Пока нет, прости. Вернусь, когда будут деньги.",
    "164": "Береги себя, брат. Скоро увидимся.",
    "165": "До скорого, Кормо!",
    "166": "Рад был тебя видеть, Корм. Пока!",
    "167": "Спасибо за всё, брат Кормо. Ещё увидимся.",
    "169": "Брат, у тебя есть плата?",
    "170": "Ты один из нас, брат. Этого я не отрицаю. Но я не знаю, как долго ты им останешься, а Зона — опасное место. Возвращайся, когда заслужишь больше уважения среди братьев.",
    "171": "Да, брат. Сколько тебе нужно?",
    "172": "Тысячи рублей будет достаточно.",
    "173": "Не мог бы ты выделить 2 500 рублей?",
    "174": "Пяти тысяч рублей должно хватить.",
    "175": "Мне нужно 10 000 рублей, брат.",
    "176": "Добро пожаловать в мой бар, брат. Сюда приходят все наши братья за тёплой едой, минутой отдыха и крепким напитком. За ним лежит Госпиталь, дом, который мы устроили себе в Зоне, той самой Зоне, которую однажды понесём всему человечеству. А пока — выпей!",
    "177": "Дай взглянуть, брат.",
    "178": "Конечно, угощайся. Еды и питья хватит на всех.",
    "179": "Взгляни, брат. В Зоне тебе понадобятся силы.",
    "180": "Вот что у меня есть сегодня. Поешь, прежде чем снова выходить.",
    "181": "Прости, брат, но ты всё ещё должен мне деньги. Сначала верни долг, потом будем торговать.",
    "182": "Я знаю несколько путей через Зону, брат.\n\nБольшинство районов и локаций стоят восемь тысяч рублей. Важные точки — десять тысяч, а сведения о скрытых проходах — двенадцать тысяч.\n\nМогу рассказать и о некоторых тайных маршрутах, если интересно. Они стоят сорок тысяч рублей, не меньше.",
    "183": "На этот у тебя не хватает, брат. Возвращайся, когда накопишь.",
    "184": "На этом почти ничего нет, боюсь.",
    "185": "Вот это полезно. Наши братья могли бы кое-чему научиться.",
    "186": "Этот зашифрован. Что бы там ни прятали, должно быть ценным, так что заплачу вдвое.",
    "187": "Заберу их у тебя. Вот [payment amount], брат.",
    "188": "Да, мне не помешает помощь. [generated radiant quest description] Возьмёшься?",
    "189": "Прости, брат, сейчас у меня нет для тебя работы. Загляни позже.",
    "190": "Хорошо. Возвращайся, когда закончишь, и береги себя.",
    "191": "Хорошая работа, брат. Рад, что ты вернулся целым. Вот [payment amount] за труды.",
    "192": "Со всеми бывает. Хочешь бросить [task name] или попробовать ещё раз?",
    "193": "Держи, брат. Пользуйся с умом. Когда вернёшь, будешь должен мне [amount owed].",
    "196": "Брат, могу я купить медицинские припасы? [Trade]",
    "197": "Наши запасы ограничены, но ты можешь взять то, что у меня есть.",
    "198": "У меня осталось немного, брат. Посмотри, что тебе нужно.",
    "199": "Вот мои припасы. Пожалуйста, пользуйся ими бережно.",
    "200": "Спасибо, брат. Прощай.",
    "201": "Я ещё зайду к тебе, брат.",
    "202": "Береги себя. Пусть Зона хранит тебя.",
    "203": "До следующего раза. Отдыхай, брат.",
    "204": "Брат, мне нужна твоя медицинская помощь.",
    "205": "Пожалуйста, вылечи мои раны. [treatment price]",
    "206": "Вот, твои раны обработаны. Пожалуйста, береги себя.",
    "207": "Пожалуйста, вылечи мою лучевую болезнь. [radiation treatment price]",
    "208": "Я вылечил лучевую болезнь. Отдохни немного, прежде чем уходить.",
    "209": "Пожалуйста, вылечи и раны, и лучевую болезнь. [combined treatment price]",
    "210": "И раны, и лучевая болезнь вылечены. Береги себя в Зоне, брат.",
    "211": "Не сейчас, спасибо.",
    "212": "Конечно, брат. Возвращайся, когда понадоблюсь.",
    "213": "Садись, и я осмотрю тебя, брат. Я могу вылечить раны сывороткой за [treatment price]. Сыворотка не снимает радиацию, но её я могу вылечить отдельно за [radiation treatment price]. Как поступим?",
    "214": "Пожалуйста, садись. Дай взглянуть. Я могу вылечить раны сывороткой за [treatment price]. Сыворотка не снимает радиацию, но её я могу вылечить отдельно за [radiation treatment price]. Как поступим?",
    "215": "Тебе пришлось нелегко. Посмотрим, что можно сделать. Я могу вылечить раны сывороткой за [treatment price]. Сыворотка не снимает радиацию, но её я могу вылечить отдельно за [radiation treatment price]. Как поступим?",
    "216": "Дай осмотрю тебя... Ты выглядишь вполне здоровым. Ран нет, признаков лучевой болезни нет. Можешь идти.",
    "217": "Руки, ноги, голова... всё в порядке. Ран нет, признаков лучевой болезни нет. Можешь идти.",
    "218": "Рад сказать, что ты выглядишь здоровым, брат. Ран нет, признаков лучевой болезни нет. Можешь идти.",
    "219": "Не о чем беспокоиться. Ты выглядишь здоровым. Ран нет, признаков лучевой болезни нет. Можешь идти.",
    "220": "Брат, есть ли для меня работа?",
    "221": "Есть, брат. Не мог бы ты принести мне набор для изготовления препаратов? Наши запасы на исходе, и он нужен, чтобы приготовить ещё.",
    "222": "Я найду его, брат.",
    "224": "Брат, я принёс тебе набор для изготовления препаратов.",
    "225": "Спасибо, брат. Это нам очень поможет.",
    "226": "Брат, расскажешь о своей работе здесь?",
    "227": "Я лечу наших братьев в Госпитале и готовлю лекарства, которые им нужны в Зоне.",
    "228": "Почему ты выбрал эту работу?",
    "229": "Зона каждый день учит нас чему-то новому. Я изучаю, что она делает с нами, чтобы помогать братьям восстанавливаться и продолжать служение.",
    "230": "Спасибо, что рассказал, брат.",
    "231": "Тогда добро пожаловать, брат. Все, кто служит Зоне, должны внести свою долю. Моя — слушать. Через это радио я слышу наших братьев по всей Зоне и несу их доклады нашему Отцу. Когда будешь готов, приходи ко мне за поручением.",
    "232": "Подойди к этой доске, брат. Каждый доклад, который наши крестоносцы шлют по радио, доходит до меня здесь. Когда будешь готов, я передам тебе следующее поручение.",
    "233": "Что ты слышишь по этому радио, брат?",
    "234": "Доклады от каждого брата на службе в поле. Наблюдения, предупреждения и призывы о помощи. Я разбираю их здесь и передаю приказы нашего Отца. Пока это радио живо, никто из нас не служит один.",
    "235": "По радио пришло сообщение, брат. [generated radiant quest description] Возьмёшься?",
    "236": "Радио молчит, брат. Пока мне нечего тебе дать.",
    "237": "Я сделаю это.",
    "238": "Пусть твой путь будет чист, брат. Я буду слушать.",
    "239": "Брат, моё поручение выполнено.",
    "240": "Я слышал об этом по радио. Хорошая работа, брат.",
    "241": "Твоё служение делает нас сильнее. Хорошая работа.",
    "242": "Спасибо, брат.",
    "243": "Спасибо, брат. Прощай.",
    "244": "Пусть Зона ведёт тебя. Я вернусь, когда понадоблюсь.",
    "245": "Прощай, брат. Я вернусь, когда будет что доложить.",
    "246": "Каковы приказы нашего Отца для Зоны?",
    "247": "[Not made yet] Задание «Убить Стрелка» будет добавлено позже.",
    "249": "Было ли что-нибудь от Монолита?",
    "250": "[Not made yet] Задание Монолита будет добавлено позже.",
    "252": "Ты должен внести свою долю, как и все наши братья. Мастера дали нам цель. Через наше служение человечество может понять Зону и спастись от собственной разрушительной природы.\n\nНо сначала ты должен встретить тех, кто поможет тебе нести это служение.\n\nНаши братья в Госпитале помогут тебе подготовиться.\n\nПоговори со Стрибогом. Он слушает наших братьев по радио и даёт поручения, когда ты готов служить.\n\nТы также должен встретить Дажьбога. Он служил Мастерам инженером ещё до создания Зоны. Он помогал собирать почтенные Генераторы, а теперь поддерживает снаряжение наших братьев.\n\nВстреть Кормобога, нашего повара. Он кормит наших братьев.\n\nТы также должен встретить Лекобога, нашего медика. Он лечит раны наших братьев.\n\nСкажи им, что я тебя послал.",
    "253": "Брат, могу я купить снаряжение и припасы? [Trade]",
    "254": "Конечно, брат. Не торопись.",
    "255": "Позволь показать снаряжение и припасы, которые у меня есть, брат.",
    "256": "Вот моё снаряжение, боеприпасы и припасы. Пожалуйста, выбирай внимательно.",
    "258": "Брат, не взглянешь на моё снаряжение? [Repair/Upgrade]",
    "259": "Конечно. Положи его на верстак, и я посмотрю, что ему нужно.",
    "260": "Давай взглянем. Забота о снаряжении — часть достойного служения.",
    "261": "Я осмотрю его внимательно, брат.",
    "264": "Спасибо за работу, брат. Прощай.",
    "265": "Пусть Зона хранит тебя. Я вернусь, когда понадобишься.",
    "266": "Отдыхай, брат. Ещё увидимся.",
    "273": "Сейчас мне больше не нужны инструменты, брат. Спасибо, что спросил.",
    "279": "Я помогу найти то, что тебе нужно.",
    "291": "Брат, готово ли снаряжение, которое я тебе оставил?",
    "292": "Ещё нет, брат. Пожалуйста, зайди чуть позже.",
    "293": "Да, брат. Вот твоё снаряжение. Пожалуйста, береги его.",
    "294": "Брат, у меня есть зашифрованный КПК, который я не могу открыть. Не мог бы ты его разблокировать?",
    "295": "Могу, брат. Это стоит [500 RU] за каждый КПК, который я открываю.",
    "296": "Вот плата, брат. [500 RU per PDA]",
    "297": "Они открыты, брат. Надеюсь, то, что на них, тебе поможет.",
    "298": "Не сейчас, спасибо.",
    "299": "Хорошо, брат.",
    "300": "Брат, не взглянешь на моё снаряжение? [Tutorial]",
    "301": "Прости, брат, но это снаряжение тебе придётся чинить самому. Ты можешь бесплатно пользоваться ближайшим верстаком; ищи тот, у которого горит лампа.\n\nБольшинство деталей оружия можно менять без верстака и ремкомплекта, но ствол — исключение. Ремкомплекты позволяют заменить любую деталь оружия на новую. Наборы для чистки очищают грязные детали прямо в оружии, включая ствол.\n\nНа верстаке можно чинить оружие и броню подходящими ремкомплектами, улучшать снаряжение и создавать новое. Я также продаю чертежи, если хочешь идей, что можно сделать.",
    "302": "Мне бы пригодился набор базовых инструментов, брат. Наши братья доверяют жизни своему снаряжению, и они помогут держать его готовым к работе Мастеров.",
    "304": "Первые инструменты помогли, брат, но для некоторых работ нужны более тонкие. Не мог бы ты найти мне набор продвинутых инструментов? Они помогут нашим братьям подготовиться к испытаниям Зоны.",
    "306": "Моему верстаку всё ещё не хватает того, что нужно нашим братьям для самых трудных работ. Если Зона позволит тебе найти набор экспертных инструментов, брат, принеси их мне. Они послужат всем нам.",
    "308": "Брат, я принёс тебе базовые инструменты.",
    "310": "Брат, я принёс тебе продвинутые инструменты.",
    "312": "Брат, я принёс тебе экспертные инструменты.",
    "314": "Отлично, спасибо, брат.",
    "315": "Отлично, спасибо, брат.",
    "316": "Отлично, спасибо, брат.",
}

KEEP_ENG = None  # filled from existing file


def load_flow() -> dict:
    for path in FLOW_CANDIDATES:
        if path.is_file():
            return json.loads(path.read_text(encoding="utf-8"))
    raise SystemExit("flow.json not found")


def sid(text_id: str) -> str:
    return f"sin_campaign_flow_{text_id}"


def esc(text: str) -> str:
    return xml.escape(text)


def phrase(pid: str, text: str | None = None, script: str | None = None,
           nxt: list[str] | None = None, pre: list[str] | None = None,
           action: list[str] | None = None, final: bool = False) -> str:
    lines = [f'      <phrase id="{pid}">']
    for item in pre or []:
        lines.append(f"        <precondition>{item}</precondition>")
    if script:
        lines.append(f"        <script_text>{script}</script_text>")
    elif text:
        lines.append(f"        <text>{text}</text>")
    for item in action or []:
        lines.append(f"        <action>{item}</action>")
    for item in nxt or []:
        lines.append(f"        <next>{item}</next>")
    if final:
        lines.append("        <is_final>1</is_final>")
    lines.append("      </phrase>")
    return "\n".join(lines)


def dialog(dialog_id: str, phrases: list[str], pre: list[str] | None = None) -> str:
    lines = [f'  <dialog id="{dialog_id}">']
    for item in pre or []:
        lines.append(f"    <precondition>{item}</precondition>")
    lines.append("    <phrase_list>")
    lines.extend(phrases)
    lines.append("    </phrase_list>")
    lines.append("  </dialog>")
    return "\n".join(lines)


def farewell(dialog_id: str, pre: str, texts: list[str]) -> str:
    phrases = []
    for index, text_id in enumerate(texts):
        phrases.append(phrase(str(index), text=sid(text_id), action=["dialogs.break_dialog"], final=True))
    # One actor_dialog can only start with phrase 0. Multiple farewells need
    # separate dialogs, or a single random script_text. Use script_text.
    return dialog(
        dialog_id,
        [phrase("0", script="sin_campaign_dialogue.farewell_" + dialog_id.split("_")[-2],
                action=["dialogs.break_dialog"], final=True)],
        [pre],
    )


def build_dialogs(flow: dict) -> str:
    blocks = [
        "<?xml version=\"1.0\" encoding=\"utf-8\"?>",
        "<!-- Sin Campaign dialogs. Greetings are start_dialog; topics are actor_dialog. -->",
        "<game_dialogs>",
        "",
        "  <!-- Chernobog greetings -->",
        dialog("sin_campaign_chernobog_greet_open", [
            phrase("0", sid("0")),
        ], ["sin_campaign_dialogue.can_chern_greet_open"]),
        dialog("sin_campaign_chernobog_greet_ready", [
            phrase("0", sid("15"), nxt=["1", "2"]),
            phrase("1", sid("16"), nxt=["3"]),
            phrase("2", sid("11"), nxt=["4"]),
            phrase("3", sid("0")),
            phrase("4", sid("12"), action=["sin_campaign_dialogue.postpone_shield", "dialogs.break_dialog"], final=True),
        ], ["sin_campaign_dialogue.can_chern_greet_ready"]),
        dialog("sin_campaign_chernobog_greet_shield", [
            phrase("0", sid("6")),
        ], ["sin_campaign_dialogue.can_chern_greet_shield"]),
        dialog("sin_campaign_chernobog_greet_service", [
            phrase("0", sid("0")),
        ], ["sin_campaign_dialogue.can_chern_greet_service"]),
        dialog("sin_campaign_chernobog_greet_done", [
            phrase("0", sid("6")),
        ], ["sin_campaign_dialogue.can_chern_greet_done"]),
        "",
        "  <!-- Chernobog topics -->",
        dialog("sin_campaign_chernobog_service", [
            phrase("0", sid("1"), nxt=["1"]),
            phrase("1", sid("252"), nxt=["2", "3"]),
            phrase("2", sid("3"), nxt=["4"]),
            phrase("3", sid("5"), nxt=["6"]),
            phrase("4", sid("4"), action=["sin_campaign_dialogue.start_among_brothers"], nxt=["5"]),
            phrase("5", sid("5"), nxt=["6"]),
            phrase("6", sid("6"), action=["sin_campaign_dialogue.start_among_brothers"]),
        ], ["sin_campaign_dialogue.can_chern_service"]),
        dialog("sin_campaign_chernobog_gift", [
            phrase("0", sid("7"), nxt=["1"]),
            phrase("1", sid("8"), nxt=["2", "3"]),
            phrase("2", sid("9"), nxt=["4"]),
            phrase("3", sid("11"), nxt=["5"]),
            phrase("4", sid("10"), action=["sin_campaign_dialogue.grant_uncharged_shield"]),
            phrase("5", sid("12"), action=["sin_campaign_dialogue.postpone_shield", "dialogs.break_dialog"], final=True),
        ], ["sin_campaign_dialogue.can_chern_gift"]),
        dialog("sin_campaign_chernobog_not_ready", [
            phrase("0", sid("13"), nxt=["1"]),
            phrase("1", sid("14"), action=["dialogs.break_dialog"], final=True),
        ], ["sin_campaign_dialogue.can_chern_not_ready"]),
        "",
        "  <!-- Stribog -->",
        dialog("sin_campaign_stribog_greet", [phrase("0", sid("17"))], ["sin_campaign_dialogue.actor_ready"]),
        dialog("sin_campaign_stribog_intro", [
            phrase("0", sid("18"), nxt=["1"]),
            phrase("1", sid("231"), action=["sin_campaign_dialogue.meet_stribog"]),
        ], ["sin_campaign_dialogue.can_stribog_intro"]),
        dialog("sin_campaign_stribog_serve", [
            phrase("0", sid("20"), nxt=["1"]),
            phrase("1", sid("232"), nxt=["2", "3"]),
            phrase("2", sid("22"), nxt=["4", "5", "9"]),
            phrase("3", sid("139")),
            phrase("4", script="sin_campaign_dialogue.stribog_offer_text", pre=["sin_campaign_dialogue.stribog_job_available"], nxt=["6", "7"]),
            phrase("5", sid("236"), pre=["sin_campaign_dialogue.stribog_job_unavailable"]),
            phrase("9", sid("236")),
            phrase("6", sid("237"), action=["sin_campaign_dialogue.accept_stribog_job"], nxt=["8"]),
            phrase("7", sid("139")),
            phrase("8", sid("238")),
        ], ["sin_campaign_dialogue.can_stribog_hub"]),
        dialog("sin_campaign_stribog_radio", [
            phrase("0", sid("233"), nxt=["1"]),
            phrase("1", sid("234")),
        ], ["sin_campaign_dialogue.can_stribog_hub"]),
        dialog("sin_campaign_stribog_handin", [
            phrase("0", sid("239"), nxt=["1"]),
            phrase("1", script="sin_campaign_dialogue.stribog_handin_text", action=["sin_campaign_dialogue.complete_stribog_job"], nxt=["2"]),
            phrase("2", sid("242")),
        ], ["sin_campaign_dialogue.can_stribog_handin"]),
        dialog("sin_campaign_stribog_strelok", [
            phrase("0", sid("246"), nxt=["1"]),
            phrase("1", sid("247")),
        ], ["sin_campaign_dialogue.can_stribog_campaign"]),
        dialog("sin_campaign_stribog_monolith", [
            phrase("0", sid("249"), nxt=["1"]),
            phrase("1", sid("250")),
        ], ["sin_campaign_dialogue.can_stribog_campaign"]),
        dialog("sin_campaign_stribog_farewell", [
            phrase("0", script="sin_campaign_dialogue.stribog_farewell", action=["dialogs.break_dialog"], final=True),
        ], ["sin_campaign_dialogue.can_stribog_hub"]),
        "",
        "  <!-- Dazhbog -->",
        dialog("sin_campaign_dazhbog_greet", [phrase("0", sid("50"))], ["sin_campaign_dialogue.actor_ready"]),
        dialog("sin_campaign_dazhbog_intro", [
            phrase("0", sid("51"), nxt=["1"]),
            phrase("1", sid("52"), action=["sin_campaign_dialogue.meet_dazhbog"]),
        ], ["sin_campaign_dialogue.can_dazhbog_intro"]),
        dialog("sin_campaign_dazhbog_generators", [
            phrase("0", sid("53"), nxt=["1"]),
            phrase("1", sid("54"), nxt=["2"]),
            phrase("2", sid("55")),
        ], ["sin_campaign_dialogue.can_dazhbog_hub"]),
        dialog("sin_campaign_dazhbog_work", [
            phrase("0", sid("56"), nxt=["1", "2", "3", "4", "9"]),
            phrase("9", sid("273")),
            phrase("1", script="sin_campaign_dialogue.dazhbog_tool_offer", pre=["sin_campaign_dialogue.dazhbog_offer_basic"], nxt=["5", "8"]),
            phrase("2", script="sin_campaign_dialogue.dazhbog_tool_offer", pre=["sin_campaign_dialogue.dazhbog_offer_advanced"], nxt=["6", "8"]),
            phrase("3", script="sin_campaign_dialogue.dazhbog_tool_offer", pre=["sin_campaign_dialogue.dazhbog_offer_expert"], nxt=["7", "8"]),
            phrase("4", sid("273"), pre=["sin_campaign_dialogue.dazhbog_no_work"]),
            phrase("5", sid("279"), action=["sin_campaign_dialogue.accept_dazhbog_tools"]),
            phrase("6", sid("279"), action=["sin_campaign_dialogue.accept_dazhbog_tools"]),
            phrase("7", sid("279"), action=["sin_campaign_dialogue.accept_dazhbog_tools"]),
            phrase("8", sid("139")),
        ], ["sin_campaign_dialogue.can_dazhbog_hub"]),
        dialog("sin_campaign_dazhbog_trade", [
            phrase("0", sid("253"), nxt=["1"]),
            phrase("1", script="sin_campaign_dialogue.dazhbog_trade_text", action=["sin_campaign_dialogue.open_dazhbog_trade"]),
        ], ["sin_campaign_dialogue.can_dazhbog_hub"]),
        dialog("sin_campaign_dazhbog_repair", [
            phrase("0", sid("258"), nxt=["1"]),
            phrase("1", script="sin_campaign_dialogue.dazhbog_repair_text", action=["dialogs.npc_is_tech"]),
        ], ["sin_campaign_dialogue.can_dazhbog_repair"]),
        dialog("sin_campaign_dazhbog_tutorial", [
            phrase("0", sid("300"), nxt=["1"]),
            phrase("1", script="sin_campaign_dialogue.dazhbog_tutorial_text"),
        ], ["sin_campaign_dialogue.can_dazhbog_tutorial"]),
        dialog("sin_campaign_dazhbog_tools_basic", [
            phrase("0", sid("308"), nxt=["1"]),
            phrase("1", sid("314"), action=["sin_campaign_dialogue.handin_dazhbog_tools"]),
        ], ["sin_campaign_dialogue.can_handin_basic"]),
        dialog("sin_campaign_dazhbog_tools_advanced", [
            phrase("0", sid("310"), nxt=["1"]),
            phrase("1", sid("315"), action=["sin_campaign_dialogue.handin_dazhbog_tools"]),
        ], ["sin_campaign_dialogue.can_handin_advanced"]),
        dialog("sin_campaign_dazhbog_tools_expert", [
            phrase("0", sid("312"), nxt=["1"]),
            phrase("1", sid("316"), action=["sin_campaign_dialogue.handin_dazhbog_tools"]),
        ], ["sin_campaign_dialogue.can_handin_expert"]),
        dialog("sin_campaign_dazhbog_repair_collect", [
            phrase("0", sid("291"), nxt=["1", "2", "3"]),
            phrase("1", sid("292"), pre=["sin_campaign_dialogue.repair_not_ready"]),
            phrase("2", sid("293"), pre=["sin_campaign_dialogue.repair_ready"], action=["sin_campaign_dialogue.return_repaired_items"]),
            phrase("3", sid("292")),
        ], ["sin_campaign_dialogue.can_dazhbog_repair_collect"]),
        dialog("sin_campaign_dazhbog_pda", [
            phrase("0", sid("294"), nxt=["1"]),
            phrase("1", script="sin_campaign_dialogue.pda_unlock_price_text", nxt=["2", "3"]),
            phrase("2", script="sin_campaign_dialogue.pda_unlock_pay_text", pre=["sin_campaign_dialogue.can_pay_pda_unlock"], action=["sin_campaign_dialogue.pay_and_unlock_pdas"], nxt=["4"]),
            phrase("3", sid("298"), nxt=["5"]),
            phrase("4", sid("297")),
            phrase("5", sid("299")),
        ], ["sin_campaign_dialogue.can_dazhbog_pda"]),
        dialog("sin_campaign_dazhbog_farewell", [
            phrase("0", script="sin_campaign_dialogue.dazhbog_farewell", action=["dialogs.break_dialog"], final=True),
        ], ["sin_campaign_dialogue.can_dazhbog_hub"]),
        "",
        "  <!-- Lekobog -->",
        dialog("sin_campaign_lekobog_greet_first", [
            phrase("0", sid("104"), action=["sin_campaign_dialogue.meet_lekobog"]),
        ], ["sin_campaign_dialogue.can_lekobog_first"]),
        dialog("sin_campaign_lekobog_greet", [phrase("0", sid("104"))], ["sin_campaign_dialogue.can_lekobog_later"]),
        dialog("sin_campaign_lekobog_trade", [
            phrase("0", sid("196"), nxt=["1"]),
            phrase("1", script="sin_campaign_dialogue.lekobog_trade_text", action=["sin_campaign_dialogue.open_lekobog_trade"]),
        ], ["sin_campaign_dialogue.can_lekobog_hub"]),
        dialog("sin_campaign_lekobog_treat", [
            phrase("0", sid("204"), nxt=["1", "2", "11"]),
            phrase("1", script="sin_campaign_dialogue.lekobog_treat_offer", pre=["dialogs.is_actor_not_healthy"], nxt=["3", "4", "5", "6"]),
            phrase("2", script="sin_campaign_dialogue.lekobog_healthy_text", pre=["dialogs.is_actor_healthy"]),
            phrase("3", script="sin_campaign_dialogue.lekobog_wound_choice", pre=["dialogs.is_actor_injured"], action=["dialogs.heal_actor_injury", "medic_effects.medic_anim"], nxt=["7"]),
            phrase("4", script="sin_campaign_dialogue.lekobog_rad_choice", pre=["dialogs.is_actor_irradiated"], action=["dialogs.heal_actor_radiation", "medic_effects.medic_rad_anim"], nxt=["8"]),
            phrase("5", script="sin_campaign_dialogue.lekobog_both_choice", pre=["dialogs.is_actor_injured_irradiated"], action=["dialogs.heal_actor_injury_radiation", "medic_effects.medic_anim"], nxt=["9"]),
            phrase("6", sid("211"), nxt=["10"]),
            phrase("7", sid("206")),
            phrase("8", sid("208")),
            phrase("9", sid("210")),
            phrase("10", sid("212")),
            phrase("11", sid("211"), nxt=["10"]),
        ], ["sin_campaign_dialogue.can_lekobog_hub"]),
        dialog("sin_campaign_lekobog_work", [
            phrase("0", sid("220"), nxt=["1"]),
            phrase("1", script="sin_campaign_dialogue.lekobog_work_offer", nxt=["2", "3"]),
            phrase("2", sid("222"), action=["sin_campaign_dialogue.accept_lekobog_job"]),
            phrase("3", sid("139")),
        ], ["sin_campaign_dialogue.can_lekobog_work"]),
        dialog("sin_campaign_lekobog_handin", [
            phrase("0", sid("224"), nxt=["1"]),
            phrase("1", sid("225"), action=["sin_campaign_dialogue.handin_lekobog_job"]),
        ], ["sin_campaign_dialogue.can_lekobog_handin"]),
        dialog("sin_campaign_lekobog_about", [
            phrase("0", sid("226"), nxt=["1"]),
            phrase("1", sid("227"), nxt=["2"]),
            phrase("2", sid("228"), nxt=["3"]),
            phrase("3", sid("229"), nxt=["4"]),
            phrase("4", sid("230"), action=["sin_campaign_dialogue.lekobog_about_done"]),
        ], ["sin_campaign_dialogue.can_lekobog_about"]),
        dialog("sin_campaign_lekobog_farewell", [
            phrase("0", script="sin_campaign_dialogue.lekobog_farewell", action=["dialogs.break_dialog"], final=True),
        ], ["sin_campaign_dialogue.can_lekobog_hub"]),
        "",
        "  <!-- Kormobog -->",
        dialog("sin_campaign_kormobog_greet_first", [
            phrase("0", sid("99"), action=["sin_campaign_dialogue.meet_kormobog"]),
        ], ["sin_campaign_dialogue.can_kormobog_first"]),
        dialog("sin_campaign_kormobog_greet", [phrase("0", sid("99"))], ["sin_campaign_dialogue.can_kormobog_later"]),
        dialog("sin_campaign_kormobog_trade", [
            phrase("0", sid("141"), nxt=["1", "2", "3"]),
            phrase("3", sid("181")),
            phrase("1", script="sin_campaign_dialogue.kormobog_trade_text", pre=["sin_campaign_dialogue.kormobog_no_debt"], action=["sin_campaign_dialogue.open_kormobog_trade"]),
            phrase("2", sid("181"), pre=["sin_campaign_dialogue.kormobog_has_debt"]),
        ], ["sin_campaign_dialogue.can_kormobog_hub"]),
        dialog("sin_campaign_kormobog_info", [
            phrase("0", sid("142"), nxt=["1"]),
            phrase("1", sid("176")),
        ], ["sin_campaign_dialogue.can_kormobog_hub"]),
        dialog("sin_campaign_kormobog_pda", [
            phrase("0", sid("145"), nxt=["1"]),
            phrase("1", sid("177"), nxt=["2", "3"]),
            phrase("2", sid("146"), action=["sin_campaign_dialogue.sell_pdas"], nxt=["4"]),
            phrase("3", sid("147")),
            phrase("4", script="sin_campaign_dialogue.pda_sale_text"),
        ], ["sin_campaign_dialogue.can_kormobog_pda"]),
        dialog("sin_campaign_kormobog_task", [
            phrase("0", sid("151"), nxt=["1", "2", "6"]),
            phrase("6", sid("189")),
            phrase("1", script="sin_campaign_dialogue.kormobog_offer_text", pre=["sin_campaign_dialogue.kormobog_job_available"], nxt=["3", "4"]),
            phrase("2", sid("189"), pre=["sin_campaign_dialogue.kormobog_job_unavailable"]),
            phrase("3", sid("152"), action=["sin_campaign_dialogue.accept_kormobog_job"], nxt=["5"]),
            phrase("4", sid("139")),
            phrase("5", sid("190")),
        ], ["sin_campaign_dialogue.can_kormobog_task"]),
        dialog("sin_campaign_kormobog_handin", [
            phrase("0", sid("153"), nxt=["1"]),
            phrase("1", script="sin_campaign_dialogue.kormobog_handin_text", action=["sin_campaign_dialogue.complete_kormobog_job"], nxt=["2"]),
            phrase("2", sid("154")),
        ], ["sin_campaign_dialogue.can_kormobog_handin"]),
        dialog("sin_campaign_kormobog_cancel", [
            phrase("0", sid("155"), nxt=["1"]),
            phrase("1", script="sin_campaign_dialogue.kormobog_cancel_text", nxt=["2", "3"]),
            phrase("2", sid("156"), action=["sin_campaign_dialogue.cancel_kormobog_job"]),
            phrase("3", sid("157")),
        ], ["sin_campaign_dialogue.can_kormobog_cancel"]),
        dialog("sin_campaign_kormobog_loan", [
            phrase("0", sid("158"), nxt=["1", "2", "10"]),
            phrase("10", sid("170")),
            phrase("1", sid("171"), pre=["sin_campaign_dialogue.kormobog_can_lend"], nxt=["3", "4", "5", "6", "7"]),
            phrase("2", sid("170"), pre=["sin_campaign_dialogue.kormobog_cannot_lend"]),
            phrase("3", sid("172"), pre=["sin_campaign_dialogue.can_borrow_1000"], action=["sin_campaign_dialogue.borrow_1000"], nxt=["8"]),
            phrase("4", sid("173"), pre=["sin_campaign_dialogue.can_borrow_2500"], action=["sin_campaign_dialogue.borrow_2500"], nxt=["8"]),
            phrase("5", sid("174"), pre=["sin_campaign_dialogue.can_borrow_5000"], action=["sin_campaign_dialogue.borrow_5000"], nxt=["8"]),
            phrase("6", sid("175"), pre=["sin_campaign_dialogue.can_borrow_10000"], action=["sin_campaign_dialogue.borrow_10000"], nxt=["8"]),
            phrase("7", sid("160")),
            phrase("8", script="sin_campaign_dialogue.loan_handover_text", nxt=["9"]),
            phrase("9", sid("159")),
        ], ["sin_campaign_dialogue.can_kormobog_loan"]),
        dialog("sin_campaign_kormobog_debt", [
            phrase("0", sid("161"), nxt=["1"]),
            phrase("1", sid("169"), nxt=["2", "3"]),
            phrase("2", sid("162"), pre=["sin_campaign_dialogue.can_repay_debt"], action=["sin_campaign_dialogue.repay_debt"]),
            phrase("3", sid("163")),
        ], ["sin_campaign_dialogue.can_kormobog_debt"]),
        dialog("sin_campaign_kormobog_farewell", [
            phrase("0", script="sin_campaign_dialogue.kormobog_farewell", action=["dialogs.break_dialog"], final=True),
        ], ["sin_campaign_dialogue.can_kormobog_hub"]),
    ]

    # Hidden-route topic: reuse installed buy_route branch bodies and prices.
    route_phrases = [
        phrase("0", sid("143"), nxt=["1"]),
        phrase("1", sid("182"), nxt=["2", "90", "91"]),
        phrase("2", sid("139")),
        phrase("90", sid("183"), pre=["sin_campaign_dialogue.route_unaffordable"]),
        phrase("91", sid("139"), pre=["sin_campaign_dialogue.route_fallback"]),
    ]
    if VANILLA_DIALOGS.is_file():
        text = VANILLA_DIALOGS.read_text(encoding="utf-8", errors="replace")
        start = text.find('<dialog id="buy_route">')
        end = text.find("</dialog>", start)
        block = text[start:end]
        # Copy route purchase phrases 5-51 and success phrase 4.
        import re
        for match in re.finditer(r'<phrase id="(\d+)">(.*?)</phrase>', block, re.S):
            pid = match.group(1)
            if pid in {"4"} or (pid.isdigit() and 5 <= int(pid) <= 51):
                body = match.group(2)
                # After a purchase, return to the topic menu by dropping the vanilla closing line.
                body = body.replace("<next>4</next>", "")
                route_phrases.append(f'      <phrase id="{pid}">{body}</phrase>')
                if pid != "4":
                    # Ensure the offer phrase can reach this route.
                    pass
        # Point the offer at every copied route phrase.
        route_next = ["2", "90", "91"] + [str(i) for i in range(5, 52)]
        route_phrases[1] = phrase("1", sid("182"), nxt=route_next)
    blocks.append(dialog(
        "sin_campaign_kormobog_routes",
        route_phrases,
        ["sin_campaign_dialogue.can_kormobog_routes"],
    ))

    # Keep Monolith reverence dialogs from the current file.
    current = (ROOT / "gamedata/configs/gameplay/dialogs_sin_campaign.xml").read_text(encoding="utf-8")
    marker = "  <!-- Monolith reverent variants."
    if marker in current:
        tail = current.split(marker, 1)[1]
        tail = tail.rsplit("</game_dialogs>", 1)[0]
        blocks.append("  <!-- Monolith reverent variants." + tail.rstrip())

    blocks.append("</game_dialogs>")
    blocks.append("")
    return "\n".join(blocks)


KEEP_IDS_PREFIX_SKIP = ()


def existing_strings(path: Path) -> list[tuple[str, str]]:
    import re
    text = path.read_text(encoding="utf-8")
    out = []
    for match in re.finditer(r'<string id="([^"]+)">\s*(?:<!--.*?-->\s*)?<text>(.*?)</text>', text, re.S):
        out.append((match.group(1), match.group(2)))
    return out


def write_strings(flow: dict) -> None:
    eng_path = ROOT / "gamedata/configs/text/eng/st_sin_campaign.xml"
    rus_path = ROOT / "gamedata/configs/text/rus/st_sin_campaign.xml"
    old_eng = {k: v for k, v in existing_strings(eng_path)}
    # RUS file is windows-1251
    rus_text = rus_path.read_bytes().decode("cp1251")
    import re
    old_rus = {}
    for match in re.finditer(r'<string id="([^"]+)">\s*(?:<!--.*?-->\s*)?<text>(.*?)</text>', rus_text, re.S):
        old_rus[match.group(1)] = match.group(2)

    updates_eng = {
        "sin_campaign_pda_under_generators": "Brother, you have been called to serve the Zone.\n\nCome to the laboratory beneath the venerable Generators. You must descend into the lower chambers. I will be waiting for you there.",
        "sin_campaign_pda_note_header": "Chernobog",
        "sin_campaign_act1_beckoning_title": "The Beckoning",
        "sin_campaign_act1_beckoning_descr": "Our Father, Chernobog, has summoned me to the laboratory beneath the venerable Generators. I must descend into the lower chambers and speak with him.",
        "sin_campaign_act1_beckoning_descr_done": "Our Father has entrusted me with the Cicatrix to preserve my life in service to the Masters. He gave it to me uncharged. Its strength must recover while I wear it on my artifact belt.",
        "sin_campaign_act1_hospital_title": "Among Brothers",
        "sin_campaign_act1_hospital_descr": "Our Father has sent me to our brothers at the Hospital. Stribog receives our brothers' reports by radio and can give me assignments. Dazhbog maintains their equipment. Kormobog feeds our brothers, and Lekobog tends to their wounds. I must speak with all four and prepare myself to serve the Zone.",
        "sin_campaign_act1_hospital_descr_done": "I have spoken with Stribog, Dazhbog, Kormobog, and Lekobog. Through their labors, our crusaders remain armed and ready to carry out the will of the Masters. I know where to seek supplies, repairs, and work. Now I must do my part.",
        "sin_campaign_af_shield_name": "Cicatrix",
        "sin_campaign_af_shield_descr": "A gravitational artifact bonded to every Sin cell fighter at initiation. Worn on the artifact belt, it drags on incoming rounds and bleeds off their velocity before they reach flesh while the field holds charge. Sustained fire frays the pull and drains its charge; when the field collapses, protection fails until the cicatrix knits fully closed again. Chernobog gives it uncharged. It recharges only while worn on the artifact belt: slowly while whole, faster while broken. On the belt, it reduces bullet damage by 70%. Only the belt deploys the field. Fused to the bearer, cannot be sold, dropped, or stashed.",
        "sin_campaign_stribog_role": "Messenger and radio quest giver at the Hospital board.",
        "sin_campaign_dazhbog_role": "Mechanic and equipment supplier.",
        "sin_campaign_lekobog_role": "Medic.",
        "sin_campaign_kormobog_role": "Chef and barkeep.",
    }
    updates_rus = {
        "sin_campaign_pda_under_generators": "Брат, тебя призвали служить Зоне.\n\nПриди в лабораторию под почтенными Генераторами. Ты должен спуститься в нижние камеры. Я буду ждать тебя там.",
        "sin_campaign_pda_note_header": "Чернобог",
        "sin_campaign_act1_beckoning_title": "Зов",
        "sin_campaign_act1_beckoning_descr": "Наш Отец, Чернобог, призвал меня в лабораторию под почтенными Генераторами. Я должен спуститься в нижние камеры и поговорить с ним.",
        "sin_campaign_act1_beckoning_descr_done": "Наш Отец доверил мне Цикатрикс, чтобы хранить мою жизнь на службе Мастерам. Он дал его мне незаряженным. Его сила должна восстановиться, пока я ношу его на поясе артефактов.",
        "sin_campaign_act1_hospital_title": "Среди братьев",
        "sin_campaign_act1_hospital_descr": "Наш Отец послал меня к нашим братьям в Госпиталь. Стрибог принимает доклады братьев по радио и может дать мне поручения. Дажьбог содержит их снаряжение. Кормобог кормит братьев, а Лекобог лечит их раны. Я должен поговорить со всеми четверыми и подготовиться служить Зоне.",
        "sin_campaign_act1_hospital_descr_done": "Я поговорил со Стрибогом, Дажьбогом, Кормобогом и Лекобогом. Их трудами наши крестоносцы остаются вооружены и готовы исполнять волю Мастеров. Я знаю, где искать припасы, ремонт и работу. Теперь я должен внести свою долю.",
        "sin_campaign_af_shield_name": "Цикатрикс",
        "sin_campaign_af_shield_descr": "Гравитационный артефакт, связанный с каждым бойцом ячейки Греха при посвящении. На поясе артефактов он тянет входящие пули и гасит их скорость, пока поле держит заряд. Длительный огонь истощает тягу и заряд; когда поле рушится, защита пропадает, пока цикатрикс снова полностью не закроется. Чернобог даёт его незаряженным. Он заряжается только на поясе артефактов: медленно, пока цел, быстрее, пока сломан. На поясе он снижает урон от пуль на 70%. Поле раскрывает только пояс. Слит с носителем, его нельзя продать, выбросить или спрятать.",
        "sin_campaign_stribog_role": "Связной и постановщик заданий у доски Госпиталя.",
        "sin_campaign_dazhbog_role": "Механик и поставщик снаряжения.",
        "sin_campaign_lekobog_role": "Медик.",
        "sin_campaign_kormobog_role": "Повар и бармен.",
    }

    extra_eng = {
        "sin_campaign_task_stribog_title": "Sin assignment",
        "sin_campaign_task_kormobog_title": "Hospital job",
        "sin_campaign_task_dazhbog_tools_title": "Workshop tools",
        "sin_campaign_task_lekobog_drugkit_title": "Drug-making kit",
        "sin_campaign_task_generic_descr": "A Hospital job is underway.",
    }
    extra_rus = {
        "sin_campaign_task_stribog_title": "Поручение Греха",
        "sin_campaign_task_kormobog_title": "Работа в Госпитале",
        "sin_campaign_task_dazhbog_tools_title": "Инструменты для мастерской",
        "sin_campaign_task_lekobog_drugkit_title": "Набор для изготовления препаратов",
        "sin_campaign_task_generic_descr": "Выполняется работа для Госпиталя.",
    }

    eng_items = []
    seen = set()
    for key, value in old_eng.items():
        eng_items.append((key, updates_eng.get(key, value)))
        seen.add(key)
    for key, value in updates_eng.items():
        if key not in seen:
            eng_items.append((key, value))
            seen.add(key)
    for key, value in extra_eng.items():
        if key not in seen:
            eng_items.append((key, value))
            seen.add(key)
    texts = flow["texts"]
    for text_id, entry in texts.items():
        key = sid(text_id)
        if key not in seen:
            eng_items.append((key, entry["text"]))
            seen.add(key)

    rus_items = []
    seen_r = set()
    for key, value in old_rus.items():
        rus_items.append((key, updates_rus.get(key, value)))
        seen_r.add(key)
    for key, value in updates_rus.items():
        if key not in seen_r:
            rus_items.append((key, value))
            seen_r.add(key)
    for key, value in extra_rus.items():
        if key not in seen_r:
            rus_items.append((key, value))
            seen_r.add(key)
    for text_id in texts:
        key = sid(text_id)
        if key not in seen_r:
            if text_id not in RUS:
                raise SystemExit(f"missing Russian translation for flow text {text_id}")
            rus_items.append((key, RUS[text_id]))
            seen_r.add(key)

    def render(items: list[tuple[str, str]], encoding: str) -> str:
        lines = [f'<?xml version="1.0" encoding="{encoding}"?>', "<string_table>", ""]
        for key, value in items:
            lines.append(f'  <string id="{key}">')
            lines.append(f"    <text>{esc(value)}</text>")
            lines.append("  </string>")
        lines.append("")
        lines.append("</string_table>")
        lines.append("")
        return "\n".join(lines)

    eng_path.write_text(render(eng_items, "utf-8"), encoding="utf-8")
    rus_path.write_bytes(render(rus_items, "windows-1251").encode("cp1251"))


def main() -> None:
    flow = load_flow()
    dialogs = build_dialogs(flow)
    (ROOT / "gamedata/configs/gameplay/dialogs_sin_campaign.xml").write_text(dialogs, encoding="utf-8")
    write_strings(flow)
    print("generated dialogs and strings")


if __name__ == "__main__":
    main()
