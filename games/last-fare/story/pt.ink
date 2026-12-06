// A Última Corrida, episódio 1. Português (língua de origem).
// Tags: "# cutscene: <id>" e "# clip: <id>" apontam para shots.json;
// "# music:", "# amb:", "# sfx:" apontam para sounds.json; "# hum: on|up|swell|off" é a mala.
// en.ink deve ter os mesmos knots, escolhas e tags.

VAR trust = 0          // quanto Aurélio confia em Dalva
VAR heat = 0           // quanto Moura desconfia dela
VAR saw_men = false    // viu o carro preto no cais
VAR felt_hum = false   // tocou a mala: morna, zumbindo
VAR knows_name = false // ele disse o nome
VAR seen_by_car = false // o carro preto viu o táxi

-> ponto

=== ponto ===
# cutscene: rank # music: title # amb: amb-rank
Duas da manhã, e a névoa já tinha engolido a cidade até a altura dos joelhos.
Meu táxi era o último do ponto. Os outros tinham ido dormir, ou beber, que de madrugada dá no mesmo.
Me chamo Dalva. # music: title
Repórter, sem jornal desde março. De madrugada, dirijo um táxi de quepe amarelo. Se isso fosse um filme, ninguém acreditaria.
Mas a cidade não liga para o que é verossímil. O aluguel também não.
Então ele apareceu. Terno bom, cara de três noites sem dormir, e uma mala de couro apertada contra o peito como se fosse um filho.
# cutscene: cab-back # sfx: door
— Três paradas — disse ele, já no banco de trás. — Antes do amanhecer. Pago o triplo.
* [Aceitar a corrida.]
    — Fechado. Para onde primeiro? # sfx: meter
    Ele soltou o ar como quem larga um peso.
    ~ trust += 1
* [Perguntar o que tem na mala.]
    — Depende. O que tem nessa mala?
    — Uma coisa que não é da sua conta. — Ele nem piscou. — O triplo, moça.
    ~ trust -= 1
    O triplo pagava o aluguel. Liguei o motor. # sfx: engine
* [Pedir o quádruplo.]
    — O triplo é pouco para quem não diz aonde vai.
    Ele tirou uma nota do bolso e deixou no painel, sem discutir. # sfx: banknote
    Quem não discute preço está com pressa. Ou com medo.
- — O cais — disse ele. — Armazém sete.
-> cais

=== cais ===
# cutscene: pier # music: pulse # amb: amb-pier # sfx: page
O cais cheirava a óleo e a mar parado. Parei longe do poste, como ele pediu.
Ele abriu a porta, hesitou, e deixou a mala no banco.
— Fique de olho nela. Cinco minutos.
E sumiu na névoa. # sfx: door
* [Esperar no carro.]
    # cutscene: cab-front # sfx: ticking
    Fiquei. Rádio desligado, a mala no retrovisor, quieta feito um gato.
    Cinco minutos viraram doze. Cada carro que passava ao longe era o carro errado.
* [Fazer o que repórter faz: ir atrás.]
    ~ saw_men = true
    Tranquei o táxi e fui rente aos armazéns, pisando leve. # sfx: steps
    # sfx: blackcar
    Perto do sete, um carro preto de faróis acesos. Dois chapéus lá dentro, duas brasas de cigarro. # sfx: lighter
    Ele falou com eles pela janela. Ninguém entregou nada. Ninguém sorriu.
    Voltei antes dele, com o coração na boca.
* [Mexer na mala.]
    ~ felt_hum = true
    Eu só queria saber o peso. Juro.
    O fecho estava trancado. Mas o couro estava morno, como se tivesse ficado ao sol. Às duas da manhã.
    # music: none # hum: on
    E lá dentro alguma coisa zumbia. Baixinho, feito geladeira de bar.
    Tirei a mão como quem tira do fogão.
- Ele voltou pálido e abraçou a mala antes mesmo de fechar a porta.
{ trust > 0:
    ~ knows_name = true
    — Aurélio — disse ele, do nada. — Meu nome. Se alguém perguntar, você nunca ouviu.
- else:
    Não disse nada. Só bateu duas vezes no encosto do meu banco: em frente.
}
{ saw_men:
    Eu não perguntei do carro preto. Ele não perguntou se eu tinha visto.
}
-> barreira

=== barreira ===
# cutscene: roadblock # music: tension # amb: amb-road # sfx: page
Na avenida do porto, cavaletes e uma lanterna na minha cara. # sfx: flashlight
# sfx: comic
— Boa noite, motor... — Ele parou e olhou o quepe. — Motorista. Sargento Moura. — Ele apoiou o braço na minha janela. — Procuramos um homem com uma mala. Viu algum?
No retrovisor, meu passageiro virou estátua.
Moura apertou os olhos para mim. — A senhora não escrevia no Diário?
— Escrevia. Agora dirijo.
* [Acobertar.]
    ~ trust += 1
    — Este aqui? Vai para a maternidade, a mulher dele está dando à luz. É a mala do bebê.
    Moura olhou a mala, olhou o homem, olhou para mim.
    — Engraçado. A da minha mulher era menor.
    * * [Insistir na história.]
        ~ heat += 1
        — Gêmeos, sargento.
        Ele riu sem vontade e mandou levantar o cavalete. Mas anotou a placa.
    * * [Mudar de assunto.]
        — O senhor vai segurar a gente até nascer?
        Ele bateu duas vezes no teto do carro. Podíamos ir.
    - - No banco de trás, alguém voltou a respirar.
* [Dizer a verdade.]
    ~ trust -= 1
    ~ heat += 1
    # music: none
    — Levo um homem com uma mala, sargento. Não sei o que tem nela.
    Meu passageiro me olhou pelo espelho como se olha um cachorro que mordeu.
    Moura iluminou a mala, o homem, a mala de novo. Pediu os documentos dele, leu devagar, devolveu.
    — Pode seguir. — E para mim, mais baixo: — Eu guardo a sua placa, moça.
* [Deixar que ele fale.]
    Ele baixou o vidro de trás com toda a calma do mundo.
    — Sou advogado, sargento. São papéis de um cliente.
    { RANDOM(0, 1) == 1:
        ~ heat += 1
        — Advogado às duas da manhã? — Moura sorriu. — Então o doutor sabe que eu posso abrir.
        Não abriu. Mas anotou a placa.
    - else:
        Moura deu de ombros. Advogado era um problema que ele não queria às duas da manhã.
    }
- O cavalete ficou para trás. A lanterna também. # sfx: barrier # music: none
-> hotel

=== hotel ===
# cutscene: hotel # music: radio # amb: amb-hotel # sfx: page
Hotel Avenida. Neon com duas letras queimadas, porteiro nenhum.
Ele desceu e levou a mala até a porta. Então parou, voltou e a deixou no banco da frente, do meu lado.
— Se eu não voltar em dez minutos, vai até a ponte e joga ela no rio. Sem abrir. — Uma pausa. — Principalmente sem abrir.
E entrou.
* [Esperar.]
    ~ seen_by_car = true
    # sfx: blackcar
    Esperei. Nove minutos. No décimo, um carro preto encostou do outro lado da rua, de faróis apagados.
    { saw_men:
        Eu conhecia aquele carro.
    - else:
        Ninguém desceu. Ninguém precisava descer.
    }
    Engatei a primeira antes de pensar.
* [Entrar atrás dele.]
    ~ seen_by_car = true
    # sfx: phone
    Saguão vazio. Um telefone fora do gancho, balançando no fio. Do outro lado, ninguém.
    A porta dos fundos batia com o vento. # sfx: backdoor
    Ele tinha ido embora. Por vontade própria ou não, isso eu nunca soube.
    Quando voltei para o táxi, um carro preto dobrava a esquina, devagar. # sfx: blackcar
* [Ir embora agora.]
    ~ heat += 1
    Dez minutos é muito tempo numa rua como aquela. Arranquei com dois. # music: none # sfx: tyres
    Furei um sinal na frente de uma viatura parada. Ótimo. # sfx: horn
    No retrovisor, o neon do hotel se apagou na névoa.
- Ele não ia voltar. Eu soube do jeito que a gente sabe que vai chover.
-> ponte

=== ponte ===
# cutscene: bridge # music: dawn # amb: amb-bridge # sfx: page
A ponte, na hora em que a noite começa a ficar cinza. Lá embaixo, o rio grosso feito café frio.
Parei no meio, desci com a mala e encostei no parapeito.
{ felt_hum:
    # hum: up
    Ela continuava morna. E zumbia mais alto agora, como se soubesse onde estava.
}
Era só soltar.
# clip: headlights # sfx: headlights
Então vieram os faróis, devagar, de dentro da névoa.
{
- heat >= 2:
    Uma viatura. Moura ao volante, sem sirene, sem pressa. # sfx: siren
- seen_by_car:
    O carro preto. # sfx: blackcar
- else:
    # sfx: bottles
    Um caminhão de leite. Só isso. Meu coração não acreditou.
}
* [Jogar a mala no rio.]
    Levantei a mala acima do parapeito e fiquei assim, de braços tremendo.
    E não soltei. Até hoje não sei dizer por quê. # music: none
* [Voltar para o carro com ela.]
    Não pensei. Às vezes é melhor não pensar.
- Joguei a mala no banco e acelerei para dentro da névoa. # music: none # sfx: tyres
-> garagem

=== garagem ===
# amb: amb-garage # sfx: garagedoor
Garagem da companhia, seis da manhã. Fechei o portão por dentro.
Sentei no banco de trás, onde ele tinha sentado, com a mala no colo.
# sfx: screwdriver # hum: on
O fecho resistiu menos do que eu esperava. Uma chave de fenda e um pouco de raiva.
# cutscene: glow # sfx: latch # hum: swell
Abri.
A luz subiu da mala e me pegou no rosto, quente feito um sol pequeno.
Não vou dizer o que vi. Ainda não.
{ heat >= 2:
    Moura tinha a minha placa. Mais cedo ou mais tarde, ia bater naquele portão.
}
{ seen_by_car:
    E o carro preto já conhecia o meu táxi de cor.
}
{ heat < 2 and not seen_by_car:
    Ninguém tinha me visto. Era nisso que eu queria acreditar.
}
{ knows_name:
    Aurélio. Eu sabia o nome dele. Para uma motorista de táxi, isso já era saber demais.
}
{ felt_hum:
    A mala tinha me avisado, lá no cais. Eu é que não quis ouvir.
}
Uma repórter sem jornal, com a maior história da cidade no colo.
# hum: off
Agora sim, eu estava encrencada.
# end # music: end
FIM DO EPISÓDIO 1
-> END
