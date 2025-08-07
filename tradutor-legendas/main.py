import ollama
import re
import os

def read_subtitle_file(file_path):
    """Lê o arquivo de legendas e retorna uma lista de blocos (timestamp + texto)."""
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()
        # Divide o conteúdo em blocos separados por linhas em branco
        blocks = content.strip().split('\n\n')
        return blocks
    except FileNotFoundError:
        print(f"Erro: Arquivo {file_path} não encontrado.")
        return None
    except Exception as e:
        print(f"Erro ao ler o arquivo: {e}")
        return None

def parse_subtitle_block(block):
    """Extrai número, timestamp e texto de um bloco de legenda."""
    lines = block.strip().split('\n')
    if len(lines) < 2:
        return None, None, None
    number = lines[0].strip()
    timestamp = lines[1].strip()
    text = ' '.join(line.strip() for line in lines[2:])
    return number, timestamp, text

def translate_text(text, model='llama3'):
    """Envia o texto para o Ollama traduzir para o português."""
    try:
        prompt = f"Translate the following text to Brazilian Portuguese, maintaining the conversational tone and context. Only translate the text content, do not modify any timestamps or numbers:\n\n{text}"
        response = ollama.generate(model=model, prompt=prompt)
        translated_text = response['response'].strip()
        return translated_text
    except Exception as e:
        print(f"Erro ao traduzir texto: {e}")
        return text  # Retorna o texto original em caso de erro

def process_subtitles(input_file, output_file, model='llama3'):
    """Processa o arquivo de legendas, traduz e salva o resultado."""
    blocks = read_subtitle_file(input_file)
    if not blocks:
        return

    translated_blocks = []
    for block in blocks:
        number, timestamp, text = parse_subtitle_block(block)
        if number and timestamp and text:
            translated_text = translate_text(text, model)
            # Monta o bloco traduzido
            translated_block = f"{number}\n{timestamp}\n{translated_text}"
            translated_blocks.append(translated_block)
        else:
            # Mantém o bloco original se não puder ser parseado
            translated_blocks.append(block)

    # Escreve o resultado no arquivo de saída
    try:
        with open(output_file, 'w', encoding='utf-8') as file:
            file.write('\n\n'.join(translated_blocks))
        print(f"Tradução concluída! Arquivo salvo em: {output_file}")
    except Exception as e:
        print(f"Erro ao salvar o arquivo: {e}")

def main():
    input_file = 'subtitles.srt'  # Substitua pelo caminho do seu arquivo de legendas
    output_file = 'translated_subtitles.srt'  # Nome do arquivo de saída
    model = 'gemma3'  # Modelo do Ollama (ajuste conforme o modelo instalado)

    if not os.path.exists(input_file):
        print(f"Arquivo de entrada {input_file} não encontrado. Por favor, verifique o caminho.")
        return

    print(f"Iniciando tradução do arquivo {input_file}...")
    process_subtitles(input_file, output_file, model)

if __name__ == '__main__':
    main()