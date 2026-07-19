import os
import time
import uuid
import hashlib
import chromadb
from core.workspace.scanner import project_scanner

INSTRUMENTATION_LIMIT = 100  # Set to None to disable limit and run fully
from core.workspace.selector import file_selector
from core.workspace.manager import workspace_manager
from core.retrieval.vector_db import vector_db
from core.retrieval.chunker import chunk_text
from core.retrieval.metadata import metadata_generator


class ProjectIngestor:
    """Orchestrates the incremental indexing pipeline."""

    def __init__(self):
        self.hashes = {}  # Store file hashes to detect changes

    async def index_project(self):
        if not workspace_manager.active_workspace:
            raise Exception("No active workspace.")

        workspace_manager.set_index_status("SCANNING")
        pipeline_start_time = time.time()
        print(f"[Ingestor] Scanning {workspace_manager.active_workspace}...")

        # 1. Scan & Select (Timed)
        scan_start = time.time()
        discovered = project_scanner.scan(workspace_manager.active_workspace)
        scan_duration = time.time() - scan_start
        
        select_start = time.time()
        selected_files = file_selector.filter(discovered)
        select_duration = time.time() - select_start
        
        print(f"[Ingestor] Discovered: {len(discovered)} files (took {scan_duration:.2f}s)")
        print(f"[Ingestor] Selected: {len(selected_files)} files (took {select_duration:.2f}s)")

        workspace_manager.set_index_status("INDEXING")
        collection_name = workspace_manager.get_active_collection_name()
        collection = vector_db.get_or_create_collection(collection_name)

        # 2. Get existing file hashes from ChromaDB metadata
        existing_files = set()
        try:
            # Fetch all metadata to check existing hashes
            existing_data = collection.get(include=["metadatas"])
            for meta in existing_data.get("metadatas", []):
                if "file_path" in meta:
                    existing_files.add(meta["file_path"])
        except Exception as e:
            print(f"[Ingestor] Error fetching existing metadata: {e}")

        # Instrumentation Counters & Timers
        total_chunks_generated = 0
        successful_metadata_calls = 0
        failed_metadata_calls = 0
        total_open_time = 0.0
        total_chunk_time = 0.0
        total_metadata_time = 0.0
        total_chroma_time = 0.0
        total_file_time = 0.0  # <-- ADDED THIS LINE
        files_processed_count = 0

        # 3. Process files
        for i, file_path in enumerate(selected_files):
            file_start_time = time.time()
            
            # Instrumentation Stop
            if INSTRUMENTATION_LIMIT is not None and i >= INSTRUMENTATION_LIMIT:
                print(f"\n[Ingestor] === INSTRUMENTATION STOP: Reached {INSTRUMENTATION_LIMIT} files ===")
                workspace_manager.set_index_status("OUTDATED")
                break
                
            try:
                # Open File (Timed)
                open_start = time.time()
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
                total_open_time += time.time() - open_start
                
                file_hash = hashlib.md5(content.encode("utf-8")).hexdigest()

                # Check if file changed
                if file_path in self.hashes and self.hashes[file_path] == file_hash:
                    continue  # Skip unchanged file

                # Progress log every 25 files
                if (i + 1) % 25 == 0:
                    print(f"[Ingestor] Progress: {i+1}/{len(selected_files)} files processed...")

                # Delete old chunks for this file
                collection.delete(where={"file_path": file_path})

                # Chunk file (Timed)
                chunk_start = time.time()
                chunks = chunk_text(content, file_path)
                total_chunk_time += time.time() - chunk_start
                total_chunks_generated += len(chunks)

                # Ingest chunks
                for chunk_text_str, chunk_meta in chunks:
                    # Generate semantic metadata (Timed)
                    meta_start = time.time()
                    try:
                        sem_meta = await metadata_generator.generate(chunk_text_str)
                        successful_metadata_calls += 1
                    except Exception as meta_exc:
                        print(f"[Ingestor] Metadata Exception: {meta_exc}")
                        sem_meta = {} # Fallback
                        failed_metadata_calls += 1
                    total_metadata_time += time.time() - meta_start

                    # Merge with structural metadata
                    full_meta = {**sem_meta, **chunk_meta, "file_hash": file_hash}

                    # Add to ChromaDB (Timed - includes embedding)
                    chroma_start = time.time()
                    collection.add(
                        documents=[chunk_text_str],
                        metadatas=[full_meta],
                        ids=[str(uuid.uuid4())],
                    )
                    total_chroma_time += time.time() - chroma_start

                # Update hash
                self.hashes[file_path] = file_hash
                files_processed_count += 1
                total_file_time += time.time() - file_start_time

            except Exception as e:
                print(f"[Ingestor] Error indexing {file_path}: {e}")

        # 4. Handle deleted files
        # (Only run if we didn't stop early for instrumentation)
        if files_processed_count == len(selected_files):
            deleted_files = existing_files - set(selected_files)
            for del_file in deleted_files:
                collection.delete(where={"file_path": del_file})
                if del_file in self.hashes:
                    del self.hashes[del_file]

        # 5. Final Instrumentation Report
        total_elapsed = time.time() - pipeline_start_time
        print(f"\n[Ingestor] === INSTRUMENTATION REPORT ===")
        print(f"Total Files Processed: {files_processed_count}")
        print(f"Total Chunks Generated: {total_chunks_generated}")
        print(f"Successful Metadata Calls: {successful_metadata_calls}")
        print(f"Failed Metadata Calls: {failed_metadata_calls}")
        
        if files_processed_count > 0:
            print(f"Average Open Time/File: {total_open_time/files_processed_count:.4f}s")
            print(f"Average Chunk Time/File: {total_chunk_time/files_processed_count:.4f}s")
            print(f"Average Metadata Time/File: {total_metadata_time/files_processed_count:.4f}s")
            print(f"Average Chroma Write Time/File: {total_chroma_time/files_processed_count:.4f}s")
            print(f"Average Total Time/File: {total_file_time/files_processed_count:.4f}s")
            if total_chunks_generated > 0:
                print(f"Average Chunks/File: {total_chunks_generated/files_processed_count:.2f}")
                
        print(f"Total Pipeline Elapsed: {total_elapsed:.2f}s")
        print(f"=====================================\n")

        # Set to READY only if we processed all files (no instrumentation limit hit)
        if files_processed_count == len(selected_files):
            workspace_manager.set_index_status("READY")
            print(f"[Ingestor] Indexing complete. {len(selected_files)} files processed.")
        else:
            print(f"[Ingestor] Indexing stopped early. State is OUTDATED.")


project_ingestor = ProjectIngestor()
