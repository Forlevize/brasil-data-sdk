import importlib.util
import sys
import unittest

HAS_MCP = importlib.util.find_spec("mcp") is not None


@unittest.skipUnless(HAS_MCP, "Install optional MCP dependency")
class MCPTests(unittest.IsolatedAsyncioTestCase):
    async def test_stdio_tools_and_call(self):
        from datetime import timedelta
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client

        script = (
            "from unittest.mock import patch; "
            "from brasil_data.mcp_server import main; "
            "p=patch('brasil_data.mcp_server.BrasilAPI.cep', "
            "return_value={'cep':'01310930','city':'São Paulo'}); "
            "p.start(); main()"
        )
        params = StdioServerParameters(command=sys.executable, args=["-c", script])
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write, read_timeout_seconds=timedelta(seconds=20)) as session:
                await session.initialize()
                tools = await session.list_tools()
                self.assertEqual({t.name for t in tools.tools}, {
                    "lookup_cep", "lookup_cnpj", "economic_indicator", "economic_series",
                    "municipality", "procurement_publications", "parliamentary_amendments"
                })
                self.assertTrue(all(t.annotations.readOnlyHint for t in tools.tools))
                result = await session.call_tool("lookup_cep", {"cep": "01310-930"})
                self.assertFalse(result.isError)
                self.assertIn("01310930", str(result.content))
                self.assertIn("BrasilAPI", str(result.content))

    def test_company_minimization(self):
        from unittest.mock import patch
        from brasil_data.mcp_server import lookup_cnpj
        with patch("brasil_data.mcp_server.BrasilAPI.cnpj", return_value={
            "cnpj": "00000000000000", "razao_social": "Example", "qsa": ["private"], "email": "not-needed"
        }):
            result = lookup_cnpj("00000000000000")
        self.assertEqual(result["data"], {"cnpj": "00000000000000", "razao_social": "Example"})

    def test_query_bounds(self):
        from brasil_data.mcp_server import economic_series, procurement_publications
        with self.assertRaises(ValueError):
            economic_series(432, last=121)
        with self.assertRaises(ValueError):
            procurement_publications("2025-01-01", "2025-01-10")
