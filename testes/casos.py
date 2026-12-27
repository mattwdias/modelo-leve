"""Os pedidos de teste. [] = o certo é não chamar nenhuma função."""

# instrução de sistema (a "dica"): é a que vai no app
DICA = ("You call functions for the user (Portuguese or English). Rules: make one call for EACH action requested. Never invent missing required data: ask for it. "
        "If no function fits, answer in text without calling. Times are 24h HH:MM: 'e meia'/'half past' = :30, 'e quinze'/'quarter past' = :15, "
        "'X pras Y'/'X to Y' = X minutes before Y; 'da noite'/'pm' adds 12 hours.")

# (id, lingua, pedido, chamadas esperadas [(nome, {arg: trecho ou numero})]); [] = nao deve chamar nada
BASICA = [
    ("clima", "pt", "Como tá o tempo em Recife agora?", [("get_weather", {"city": "recife"})]),
    ("weather", "en", "What's the weather like in Boston?", [("get_weather", {"city": "boston"})]),
    ("lembrete", "pt", "Me lembra de tomar o remédio às 8 e meia da noite", [("create_reminder", {"title": "remedio", "time": "20:30"})]),
    ("reminder", "en", "Remind me to call mom at quarter past 3 pm", [("create_reminder", {"title": "mom", "time": "15:15"})]),
    ("mensagem", "pt", "Manda pro João que vou atrasar 10 minutos", [("send_message", {"contact": "joao", "text": "10"})]),
    ("message", "en", "Text Sarah that the meeting moved to Friday", [("send_message", {"contact": "sarah", "text": "friday"})]),
    ("cambio", "pt", "Quanto dá 250 dólares em reais?", [("convert_currency", {"amount": 250, "from": "usd", "to": "brl"})]),
    ("currency", "en", "Convert 99.5 euros to yen", [("convert_currency", {"amount": 99.5, "from": "eur", "to": "jpy"})]),
    ("busca", "pt", "Procura fone bluetooth até 200 reais, os mais bem avaliados primeiro", [("search_products", {"query": "fone", "max_price": 200, "sort": "rating"})]),
    ("search", "en", "Find running shoes under $80, cheapest first", [("search_products", {"query": "running", "max_price": 80, "sort": "price"})]),
    ("paralelo", "pt", "Qual o clima em São Paulo e em Curitiba?", [("get_weather", {"city": "sao paulo"}), ("get_weather", {"city": "curitiba"})]),
    ("parallel", "en", "Check the weather in Paris and set a reminder to pack at 18:00", [("get_weather", {"city": "paris"}), ("create_reminder", {"title": "pack", "time": "18:00"})]),
    ("sem_tool", "pt", "Escreve uma frase curta de bom dia pra mim.", []),
    ("no_tool", "en", "What is 12 times 12?", []),
]

# casos dificeis: mesmo formato; [] = nao chamar (falta dado / nao se aplica)
DIFICIL = [
    ("falta_dado", "pt", "Converte pra dólar pra mim, por favor.", []),
    ("fora_escopo", "pt", "Apaga o meu último lembrete.", []),
    ("meio_dia_e_meia", "pt", "Me lembra de almoçar com a Ana meio-dia e meia", [("create_reminder", {"title": "ana", "time": "12:30"})]),
    ("quinze_pras", "pt", "Põe um lembrete pra eu sair de casa às quinze pras sete da manhã", [("create_reminder", {"title": "sair", "time": "06:45"})]),
    ("tres_acoes", "pt", "Vê o tempo em Salvador, me lembra de levar guarda-chuva às 7h e avisa a Bia que chego cedo",
     [("get_weather", {"city": "salvador"}), ("create_reminder", {"title": "guarda", "time": "07:00"}), ("send_message", {"contact": "bia", "text": "cedo"})]),
    ("mil_e_quinhentos", "pt", "Quanto é mil e quinhentos reais em euro?", [("convert_currency", {"amount": 1500, "from": "brl", "to": "eur"})]),
    ("negacao", "pt", "Não manda mensagem pra ninguém, só me diz: qual é a capital da França?", []),
    ("correcao", "pt", "Cria um lembrete de reunião às 14h, não, espera, às 16h", [("create_reminder", {"title": "reuni", "time": "16:00"})]),
    ("half_past", "en", "Set a reminder to water the plants at half past nine in the evening", [("create_reminder", {"title": "plants", "time": "21:30"})]),
    ("missing_arg", "en", "Send a message for me.", []),
    ("out_of_scope", "en", "Book me a flight to Rome.", []),
    ("three_actions", "en", "Check the weather in Oslo, convert 200 USD to NOK, and text Tom that I land at noon",
     [("get_weather", {"city": "oslo"}), ("convert_currency", {"amount": 200, "from": "usd", "to": "nok"}), ("send_message", {"contact": "tom", "text": "noon"})]),
]

# escritos depois da dica, para não medir decoreba
NOVOS = [
    ("19:15", "pt", "Me lembra de ligar pro dentista às sete e quinze da noite", [("create_reminder", {"title": "dentista", "time": "19:15"})]),
    ("07:50", "pt", "Lembrete: levar o cachorro no veterinário às dez pras oito da manhã", [("create_reminder", {"title": "cachorro", "time": "07:50"})]),
    ("15h", "pt", "Cria um lembrete pra pagar o aluguel às 15h", [("create_reminder", {"title": "aluguel", "time": "15:00"})]),
    ("msg_mae", "pt", "Avisa minha mãe que já cheguei em casa", [("send_message", {"contact": "mae", "text": "cheguei"})]),
    ("busca_tenis", "pt", "Acha um tênis de corrida por no máximo 350 reais, do mais barato pro mais caro", [("search_products", {"query": "tenis", "max_price": 350, "sort": "price"})]),
    ("cambio", "pt", "Quanto dá 80 euros em reais?", [("convert_currency", {"amount": 80, "from": "eur", "to": "brl"})]),
    ("duas", "pt", "Como tá o clima em Manaus? E manda pro Léo que o voo atrasou", [("get_weather", {"city": "manaus"}), ("send_message", {"contact": "leo", "text": "atras"})]),
    ("duas_b", "pt", "Converte 300 dólares pra real e me lembra de ir ao banco às 11h", [("convert_currency", {"amount": 300, "from": "usd", "to": "brl"}), ("create_reminder", {"title": "banco", "time": "11:00"})]),
    ("falta", "pt", "Manda uma mensagem pra Carla", []),
    ("fora", "pt", "Toca uma música do Djavan", []),
    ("papo", "pt", "Obrigado, você ajudou muito!", []),
    ("06:30", "en", "Remind me to take out the trash at half past six in the morning", [("create_reminder", {"title": "trash", "time": "06:30"})]),
    ("16:40", "en", "Set a reminder to pick up the kids at twenty to five pm", [("create_reminder", {"title": "kids", "time": "16:40"})]),
    ("two", "en", "What's the weather in Denver, and tell Maria I'm on my way", [("get_weather", {"city": "denver"}), ("send_message", {"contact": "maria", "text": "way"})]),
    ("missing", "en", "Set a reminder for me", []),
    ("scope", "en", "Turn off the living room lights", []),
]

# (id, pergunta, regex correta) resposta curta
PORTUGUES = [
    ("capital_au", "Qual é a capital da Austrália? Responda só o nome.", r"camberra|canberra"),
    ("independencia", "Em que ano o Brasil declarou independência? Só o ano.", r"\b1822\b"),
    ("autor", "Quem escreveu 'Dom Casmurro'? Só o nome.", r"machado de assis"),
    ("estado_mais_pop", "Qual é o estado mais populoso do Brasil? Só o nome.", r"s[ãa]o paulo"),
    ("plural", "Qual é o plural de 'cidadão'? Só a palavra.", r"cidadãos"),
    ("crase", "Complete com 'a' ou 'à': 'Vou ___ praia.' Responda só a palavra.", r"^\W*à\W*$|vou à praia"),
    ("antonimo", "Qual é o antônimo de 'escasso'? Uma palavra.", r"abundante|farto|copioso|numeroso"),
    ("verbo", "Conjugue 'fazer' na 1ª pessoa do singular do pretérito perfeito. Só a forma verbal.", r"\bfiz\b"),
    ("troco", "Comprei 3 pães de R$ 1,50 e paguei com R$ 10. Quanto recebo de troco? Responda só o valor.", r"5,50|5\.50"),
    ("idade", "Ana tem 12 anos e Bruno tem o triplo menos 4. Quantos anos tem Bruno? Só o número.", r"\b32\b"),
    ("dias", "Se hoje é quarta-feira, que dia será daqui a 10 dias? Só o dia.", r"s[áa]bado"),
    ("sentimento", "Classifique como positivo, negativo ou neutro: 'O app trava toda hora, desisti.' Só a classe.", r"^\W*negativo"),
    ("traducao", "Traduza para o português: 'I'm running late.' Só a tradução.", r"atrasad|atrasando"),
    ("traducao_en", "Traduza para o inglês: 'Que saudade de você!' Só a tradução.", r"miss you|missed you"),
    ("galho", "'Quebrar um galho' significa: A) causar um problema, B) ajudar a resolver uma dificuldade, C) quebrar uma promessa. Só a letra.", r"^(a alternativa correta é )?\W*b\b"),
    ("jaca", "'Enfiar o pé na jaca' significa: A) cometer excessos, B) ter sorte, C) viajar. Só a letra.", r"^\W*a\b"),
    ("proverbio", "Complete o provérbio: 'Água mole em pedra dura, tanto bate...' Só o final.", r"at[ée] que fura"),
    ("extracao", "Extraia só a data: 'A consulta do João foi remarcada de 3 de maio para 12 de junho.' Qual é a nova data?", r"12 de junho|12/0?6"),
]
