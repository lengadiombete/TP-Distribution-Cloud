import Pyro5.api

DOCUMENTS = {
    "doc_001": "Rapport annuel 2024",
    "doc_002": "Politique de sécurité",
    "doc_003": "Guide utilisateur"
}

@Pyro5.api.expose
class DocumentService:

    def list_documents(self):
        return list(DOCUMENTS.keys())

    def get_document_content(self, doc_id):

        if doc_id not in DOCUMENTS:
            raise KeyError("Document introuvable")

        return DOCUMENTS[doc_id]


with Pyro5.api.Daemon() as daemon:

    ns = Pyro5.api.locate_ns()

    uri = daemon.register(DocumentService)

    ns.register("bank.documents.service", uri)

    print("DocumentService prêt")

    daemon.requestLoop()