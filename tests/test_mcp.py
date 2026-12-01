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

    async def test_company_minimization(self):
        from unittest.mock import patch
        from brasil_data.mcp_server import lookup_cnpj
        with patch("brasil_data.mcp_server.BrasilAPI.cnpj", return_value={
            "cnpj": "00000000000000", "razao_social": "Example", "qsa": ["private"], "email": "not-needed"
        }):
            result = await lookup_cnpj("00000000000000")
        self.assertEqual(result["data"], {"cnpj": "00000000000000", "razao_social": "Example"})

    async def test_query_bounds(self):
        from brasil_data.mcp_server import economic_series, procurement_publications
        with self.assertRaises(ValueError):
            await economic_series(432, last=121)
        with self.assertRaises(ValueError):
            await procurement_publications("2025-01-01", "2025-01-10")


    async def test_parallel_io_does_not_block_event_loop(self):
        import asyncio
        import threading
        from unittest.mock import patch
        from brasil_data.mcp_server import lookup_cep
        started = threading.Event()
        release = threading.Event()

        def slow(cep):
            started.set()
            release.wait(2)
            return {"cep": cep}

        with patch("brasil_data.mcp_server.BrasilAPI.cep", side_effect=slow):
            task = asyncio.create_task(lookup_cep("01310930"))
            try:
                self.assertTrue(await asyncio.to_thread(started.wait, 1))
                self.assertFalse(task.done())
            finally:
                release.set()
                await task

    async def test_pncp_page_metadata(self):
        from unittest.mock import patch
        from brasil_data.mcp_server import procurement_publications
        with patch("brasil_data.mcp_server.PNCP.publications", return_value={
            "data": [{"numeroControlePNCP": "example"}], "numeroPagina": 2,
            "totalRegistros": 393, "totalPaginas": 8, "paginasRestantes": 6
        }) as query:
            result = await procurement_publications("2025-01-01", "2025-01-01", page=2, page_size=50)
        self.assertEqual(result["records_returned"], 1)
        self.assertEqual(result["pages_remaining"], 6)
        self.assertEqual(query.call_args.kwargs["page_size"], 50)
