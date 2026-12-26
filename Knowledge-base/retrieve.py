from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import PromptAgentDefinition, MCPTool
from azure.identity import DefaultAzureCredential

# Provide agent configuration details
mcp_endpoint = "{search_service_endpoint}/knowledgebases/{knowledge_base_name}/mcp?api-version=2025-11-01-preview"
project_connection_id = "{project_connection_id}"
project_endpoint = "{project_endpoint}"
instructions = "{instructions}"

# Create project client
project_client = AIProjectClient(
    endpoint=project_endpoint,
    credential=DefaultAzureCredential()
)

# Create MCP tool with knowledge base connection
mcp_kb_tool = MCPTool(
    server_label="knowledge-base",
    server_url=mcp_endpoint,
    require_approval="never",
    allowed_tools=["knowledge_base_retrieve"],
    project_connection_id=project_connection_id
)

# Create agent with MCP tool
agent = project_client.agents.create_version(
    agent_name="{agent_name}",
    definition=PromptAgentDefinition(
        model="{deployed_LLM}",
        instructions=instructions,
        tools=[mcp_kb_tool]
    )
)
