# Definindo o idioma
language = 'pt'

# Fazendo a capitura do áudio
from IPython.display import Audio, display, Javascript
from google.colab import output
from base64 import b64decode

RECORD = """
const sleep = time => new Promise(resolve => setTimeout(resolve, time))
const b2text = blob => new Promise(resolve => {
  const reader = new FileReader()
  reader.onloadend = e => resolve(e.srcElement.result)
  reader.readAsDataURL(blob)
})
var record = time => new Promise(async resolve => {
  stream = await navigator.mediaDevices.getUserMedia({ audio: true })
  recorder = new MediaRecorder(stream)
  chunks = []
  recorder.ondataavailable = e => chunks.push(e.data)
  recorder.start()
  await sleep(time)
  recorder.onstop = async () =>{
    blob = new Blob(chunks)
    text = await b2text(blob)
    resolve(text)
  }
  recorder.stop()
})
"""

def record(sec=5):
  display(Javascript(RECORD))
  js_result = output.eval_js('record(%s)' % (sec * 1000))
  audio = b64decode(js_result.split(',')[1])
  file_name = 'request_audio.wav'
  with open(file_name, 'wb') as f:
    f.write(audio)
  return f'/content/{file_name}'

print('Ouvindo...\n')
record_file = record()
display(Audio(record_file, autoplay=True))

# Instalando o whisper
!pip install git+https://github.com/openai/whisper.git -q

# Trasncrevendo o áudio
import whisper

model = whisper.load_model("small") # para saber mais https://github.com/openai/whisper#available-models-and-languages
result = model.transcribe(record_file, fp16=False, language=language)
transcription = result["text"]
print(transcription)

# Instala a biblioteca do google-generativeai
!pip install -q google-generativeai

# Configure a Chave da API do Google
import google.genai as genai
from google.colab import userdata

# Obtém a chave da API do Google dos segredos do Colab
client = genai.Client(api_key= 'API_KEY') #coloque a chave aqui

response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=transcription
)

print(response.text)

# Instala o gTTS
!pip install gTTS

from gtts import  gTTS

# Cria um objeto gTTS com a resposta gerada pelo Gemini e a língua que será sintetizada em voz (variável "language")
gtts_object = gTTS(text=response.text, lang=language, slow=False)

# Salva o áudio da resposta no arquivo especificado (neste caso foi em uma pasta padrão do Google Colab)
response_audio = "/content/response_audio.wav"
gtts_object.save(response_audio)

# Reproduz o áudio da resposta salvo no arquivo
display(Audio(response_audio, autoplay=True))
