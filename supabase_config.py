from supabase import create_client, Client

url = "https://ufiovibeijdaxxkvumzy.supabase.co"
key = "sb_secret_CQFArKGnyyse4JEEGoU2Aw_EeD0ZcJM"
supabase: Client = create_client(url, key)


def query_policy_from_db(policy_number: str):
    """
    Query Supabase DB for given Policy Number and print results.
    """
    response = (
        supabase.table("general_information")
        .select("*")
        .eq("policy_number", policy_number)
        .execute()
    )

    if response.data:
        print("✅ Data found in DB:")
        for row in response.data:
            print(row)
        return response.data
    else:
        print(f"❌ No records found in DB for Policy Number: {policy_number}")
