"""Builders of the local catalog index (96-Local Testing/00-Tools/22-catalogs.py): one module per family of sources, run
in the order of their file names. Each builder module ends with BUILD, {source key: function}; a function fetches through
_00_fetch.py, writes its file under judges/, libs/ or wikis/ and its row under manifest/, and _18_manifest.py joins the
rows into MANIFEST.tsv.
"""
