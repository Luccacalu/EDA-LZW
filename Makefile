.PHONY: all clean

all:
	chmod +x lzw_tool

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
