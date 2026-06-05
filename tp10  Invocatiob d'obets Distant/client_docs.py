import Pyro5.api

ns = Pyro5.api.locate_ns()

uri = ns.lookup("bank.documents.service")

with Pyro5.api.Proxy(uri) as doc:

    print("Liste des documents :")
    print(doc.list_documents())

    print("\nContenu du document :")
    print(doc.get_document_content("doc_001"))