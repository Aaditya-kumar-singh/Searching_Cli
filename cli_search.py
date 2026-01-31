import requests
import argparse
import sys
import cmd
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.markdown import Markdown
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich import print as rprint

console = Console()

class SearchShell(cmd.Cmd):
    intro = ''
    prompt = '[bold cyan](search)[/bold cyan] '
    
    def preloop(self):
        console.print(Panel.fit(
            "[bold blue]🕵️‍♀️ Advanced Search Agent CLI[/bold blue]\n"
            "[italic white]Secure. Anonymous. Agentic.[/italic white]",
            border_style="blue"
        ))
        console.print("[dim]Type 'help' or '?' for commands. 'tor' to toggle anonymity.[/dim]\n")

    def __init__(self, api_url="http://127.0.0.1:8000", tor=False, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.api_url = api_url
        self.tor = tor
        if self.tor:
            console.print("[bold green]🛡️  Anonymity Mode: ON (Tor)[/bold green]")

    def do_search(self, arg):
        """
        Search for a query. 
        Usage: search <query>
        Example: search agentic coding
        """
        if not arg:
            console.print("[red]❌ Please provide a query.[/red]")
            return
            
        with console.status(f"[bold green]🔎 Searching for: '{arg}'...[/bold green]", spinner="dots"):
            try:
                resp = requests.get(
                    f"{self.api_url}/search",
                    params={"q": arg, "max_results": 5, "use_tor": self.tor},
                    timeout=30
                )
                resp.raise_for_status()
                results = resp.json()
            except Exception as e:
                console.print(f"[bold red]❌ Error:[/bold red] {e}")
                return

        if not results:
            console.print("[yellow]❌ No results found.[/yellow]")
            return

        # Render Results Table
        table = Table(title=f"Results for '{arg}'", show_header=True, header_style="bold magenta")
        table.add_column("#", style="dim", width=4)
        table.add_column("Title", style="bold cyan")
        table.add_column("Snippet")
        
        for i, res in enumerate(results, 1):
            table.add_row(str(i), f"[link={res['link']}]{res['title']}[/link]", res['snippet'][:150] + "...")
            
        console.print(table)
        console.print(f"\n[dim]Tip: Type 'deep_search {arg}' to compile a report.[/dim]\n")

    def do_deep_search(self, arg):
        """
        Search + Scrape top 3 pages -> Save Markdown Report.
        Usage: deep_search <query>
        """
        if not arg:
            console.print("[red]❌ Please provide a query.[/red]")
            return
            
        console.print(f"[bold blue]🕵️‍♀️ Deep Web Scan for:[/bold blue] '{arg}'")
        
        # 1. Search
        with console.status("[bold cyan]Step 1: finding targets...[/bold cyan]"):
            try:
                resp = requests.get(
                    f"{self.api_url}/search",
                    params={"q": arg, "max_results": 3, "use_tor": self.tor},
                    timeout=30
                )
                results = resp.json() if resp.status_code == 200 else []
            except Exception:
                results = []

        if not results:
            console.print("[red]❌ No results found.[/red]")
            return

        # 2. Parallel Scraping with Progress Bar
        import concurrent.futures
        scraped_data = []

        def task(item):
            try:
                s_resp = requests.post(f"{self.api_url}/scrape", json={"url": item['link']}, timeout=45)
                if s_resp.status_code == 200:
                    content = s_resp.json().get("content_preview", "No content.")
                    return (item, content)
                return (item, f"Failed: {s_resp.status_code}")
            except Exception as e:
                return (item, f"Error: {e}")

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            transient=True
        ) as progress:
            task_id = progress.add_task("[green]Step 2: Scrape & Analyze...", total=len(results))
            
            with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
                futures = [executor.submit(task, res) for res in results]
                for future in concurrent.futures.as_completed(futures):
                    data = future.result()
                    scraped_data.append(data)
                    progress.advance(task_id)

        # 3. Compile Report
        safe_filename = "".join([c for c in arg if c.isalnum() or c in (' ', '_')]).rstrip().replace(' ', '_')
        report_filename = f"report_{safe_filename}.md"
        
        try:
            with open(report_filename, "w", encoding="utf-8") as f:
                f.write(f"# Deep Search Report: {arg}\n\n")
                f.write(f"Generated by Advanced Search Agent\n\n---\n\n")
                
                for item, content in scraped_data:
                    f.write(f"## {item['title']}\n")
                    f.write(f"**Source**: {item['link']}\n\n")
                    f.write(f"{content}\n\n---\n\n")
                        
            console.print(Panel(f"✅ Report saved to: [bold underline]{report_filename}[/bold underline]", style="green"))
            
        except Exception as e:
            console.print(f"[red]❌ Failed to write report: {e}[/red]")

    def do_scrape(self, arg):
        """Scrape <url>"""
        if not arg:
            console.print("[red]❌ URL required.[/red]")
            return

        with console.status(f"[cyan]🕷️ Scraping: {arg}...[/cyan]"):
            try:
                resp = requests.post(f"{self.api_url}/scrape", json={"url": arg})
                resp.raise_for_status()
                data = resp.json()
                content = data.get("content_preview", "")
                
                console.print(Panel("Content Preview", style="bold magenta"))
                console.print(Markdown(content[:2000] + "\n\n*(preview truncated)*"))
                
            except Exception as e:
                 console.print(f"[red]❌ Error: {e}[/red]")

    def do_tor(self, arg):
        """Toggle Tor mode on/off"""
        self.tor = not self.tor
        status = "[bold green]ON[/bold green]" if self.tor else "[bold red]OFF[/bold red]"
        console.print(f"🛡️  Tor Mode is now {status}")

    def default(self, line):
        """Handle unknown commands as search queries"""
        if line.strip().lower() in ['eof', 'exit', 'quit']:
            return self.do_exit(line)
        console.print(f"[dim]🔄 Unknown command '{line.split()[0]}'. Searching...[/dim]")
        self.do_search(line)

    def do_exit(self, arg):
        """Exit the shell"""
        console.print("[bold yellow]Bye! 👋[/bold yellow]")
        return True
    
    # Aliases
    do_s = do_search
    do_d = do_deep_search
    do_q = do_exit

def main():
    parser = argparse.ArgumentParser(description="CLI Search Tool using Local API")
    parser.add_argument("--tor", action="store_true", help="Start with Tor mode enabled")
    parser.add_argument("--api", default="http://127.0.0.1:8000", help="API URL")
    
    args = parser.parse_args()
    
    # Enable Rich Color support for Windows legacy terminals if needed
    try:
        import colorama
        colorama.init()
    except ImportError:
        pass

    SearchShell(api_url=args.api, tor=args.tor).cmdloop()

if __name__ == "__main__":
    main()
