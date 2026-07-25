from feature_dev_graph import start_feature_dev

if __name__ == "__main__":
    besoin = "En tant qu'Advisor, je veux pouvoir filtrer la liste des demandes de crédit par statut (En attente, Approuvé, Rejeté) directement depuis l'interface, afin de retrouver plus rapidement les dossiers qui nécessitent mon attention."
    result = start_feature_dev(besoin, "test-thread-123")
    
    print("=== Résultat ===")
    print(f"User Story: {result['user_story']}")
    print(f"PRD: {result['prd']}")
    print(f"Code Changes: {len(result['code_changes'])} fichiers")
    print("Messages:")
    for msg in result['messages']:
        print(f"- {msg}")
