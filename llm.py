
from openai import OpenAI
import re

def get_client(api_key):
    return OpenAI(
        base_url="https://ollama.com/v1",
        api_key=api_key
    )


def generate_response(client, model, prompt, system_prompt):

    response=client.chat.completions.create(
        model=model,
        messages=[
            {"role":"system","content":system_prompt},
            {"role":"user","content":prompt}
        ],
        temperature=0.2
    )

    return response.choices[0].message.content


def summarize_document(data, api_key, model):

    client=get_client(api_key)

    pages=data["pages"]
    summaries=[]

    system_prompt="You are a document analysis assistant. Summarise accurately using only the supplied document content. Preserve important facts, figures, dates and technical terminology. Do not invent information."

    for start in range(0,len(pages),3):

        page_group=pages[start:start+3]

        content="\n\n".join(
            f"Page {page['page_number']}:\n{page['content']}"
            for page in page_group
        )

        if not content.strip():
            continue

        summary=generate_response(
            client,
            model,
            f"Summarise the following document pages:\n\n{content}",
            system_prompt
        )

        summaries.append(summary)

    if not summaries:
        return "No extractable text found."

    if len(summaries)==1:
        return summaries[0]

    combined_summary="\n\n".join(summaries)

    return generate_response(
        client,
        model,
        f"Create one coherent summary from these section summaries. Remove repetition and retain all important information:\n\n{combined_summary}",
        system_prompt
    )


def answer_question(data, question, api_key, model):

    client=get_client(api_key)

    stopwords={
        "what","when","where","which","who","why","how",
        "the","is","are","was","were","a","an","and","or",
        "of","in","to","for","on","with","from","does",
        "do","did","explain","describe","tell","about"
    }

    keywords=set(re.findall(r"\b\w+\b",question.lower()))-stopwords

    ranked_pages=[]

    for page in data["pages"]:

        content=page["content"]

        words=set(re.findall(r"\b\w+\b",content.lower()))

        score=len(keywords.intersection(words))

        if score>0:
            ranked_pages.append((score,page))

    ranked_pages.sort(key=lambda item:item[0],reverse=True)

    selected_pages=ranked_pages[:5]

    if not selected_pages:
        return "No relevant information was found in the document."

    context="\n\n".join(
        f"Page {page['page_number']}:\n{page['content']}"
        for score,page in selected_pages
    )

    system_prompt="You are a document question-answering assistant. Answer using only the supplied document excerpts. Do not use outside knowledge or invent facts. Include page numbers as references. If the provided excerpts do not contain sufficient information, explicitly state that the answer cannot be determined from the retrieved content."

    return generate_response(
        client,
        model,
        f"Document excerpts:\n\n{context}\n\nQuestion: {question}",
        system_prompt
    )
