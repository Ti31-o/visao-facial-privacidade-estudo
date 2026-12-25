# Visão facial para privacidade — detecção e anonimização (estudo)

Projeto **de estudo** do Tiago Otoni Araujo com Python, OpenCV e uma
camada opcional de LLM/IA generativa. **Não é experiência
profissional nem sistema de produção.**

## O que ele faz — e o que ele deliberadamente NÃO faz

Faz:

- **Detecta** onde há rostos numa imagem (caixas delimitadoras) com o
  classificador Haar cascade do OpenCV e **conta** quantos são.
- **Anonimiza** borrando fortemente essas regiões e salvando uma
  cópia pronta para compartilhar sem expor as pessoas.
- Gera um **relatório textual** a partir da contagem, com LLM/IA
  generativa opcional (ver abaixo).

Não faz, por decisão de projeto:

- **Não identifica ninguém.** Não há reconhecimento facial, não há
  embeddings, templates ou vetores faciais, não há comparação entre
  rostos nem banco de pessoas. O sistema sabe *onde* um rosto está,
  nunca *de quem* ele é.
- Não envia imagem nem recorte de rosto para nenhum LLM.

Detecção e identificação são coisas diferentes: detectar é achar a
região; identificar é dizer quem é a pessoa. Este projeto fica só
no primeiro lado, que é o lado útil para privacidade — por exemplo,
borrar rostos antes de postar uma foto de um evento ou de um local
de trabalho.

## A camada de LLM / IA generativa

`relatorio_llm.py` transforma **só a contagem** (quantos rostos,
qual método) num texto legível:

- Modo `demo` (padrão): relatório local por template, rotulado como
  demonstração. Não chama nenhum modelo e não precisa de chave.
- Modo `gemini`: chama a API do Gemini enviando apenas o prompt com
  as contagens, se `GEMINI_API_KEY` estiver definida. **Não testado**
  neste estudo (sem chave durante o desenvolvimento).

Em nenhum modo imagem, recorte ou dado de pessoa sai da máquina
para o modelo de linguagem.

## Como rodar

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# imagem sintética de teste (só formas, nenhuma pessoa real)
.venv/bin/python gerar_imagem_sintetica.py

# detectar + anonimizar + relatório demo
.venv/bin/python main.py exemplos/imagem-sintetica.png exemplos/imagem-anonimizada.png

# testes
.venv/bin/python -m pytest -q
```

Requer OpenCV 4.x (`opencv-python-headless>=4.8,<5`): o OpenCV 5
removeu os arquivos Haar cascade usados aqui. Se o cascade não
estiver disponível, o código cai num fallback rotulado
(`fallback-sem-detector`) que não detecta nada e avisa — nunca
inventa uma detecção.

## Verificação feita

- **10 testes automatizados passando** (`pytest -q`): geração da
  imagem sintética, detecção retornando caixas bem-formadas, borrão
  mudando pixels dentro da caixa e preservando fora dela, imagem
  sem caixas inalterada, erro claro para arquivo inexistente,
  relatório demo rotulado e só com contagem, modo Gemini falhando
  com mensagem clara sem chave.
- A imagem de exemplo é **sintética** (círculos e formas desenhados
  por código). O Haar cascade detectou **0 rostos** nela — esperado,
  desenho não é rosto —, então `imagem-anonimizada.png` saiu igual à
  original. O borrão em si é demonstrado em
  `exemplos/imagem-sintetica-borrada.png`, gerada borrando a caixa
  conhecida do desenho, e coberto por teste.
- **Não foi testado com foto de pessoa real** neste estudo. Com uma
  foto frontal nítida, o Haar cascade costuma detectar; é só rodar
  o `main.py` apontando para ela.

## Limites honestos

- Haar cascade é técnica clássica (2001): funciona bem em rosto
  frontal, erra em perfil, rosto pequeno, oclusão, pouca luz e pode
  dar falso positivo. Não é o estado da arte em detecção.
- Borrão forte protege no compartilhamento casual, mas não é
  garantia absoluta: contexto, roupa, local e metadados (EXIF com
  GPS, por exemplo) também podem identificar alguém. Este projeto
  não remove metadados.
- Sem interface gráfica, sem vídeo em tempo real, sem deploy.
- O modo Gemini do relatório está escrito, mas não executado.

## Nota de privacidade e uso responsável

Use só em imagens suas ou com autorização das pessoas retratadas.
Anonimizar antes de compartilhar é o uso pretendido. Não adapte
este código para identificar, rastrear ou vigiar pessoas — além de
não ser o objetivo, identificação biométrica sem base legal viola a
LGPD (dado biométrico é dado pessoal sensível, art. 5º, II).
