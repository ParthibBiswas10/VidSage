# VidSage

Vidoe Assiatnt using RAG

# Audio Chunking – `chunk_audio()` Summary

**Purpose:** Divide one large WAV audio file into smaller audio files (chunks) and return their file locations.

### Step-by-step explanation

1. **Load audio**

   ```python
   audio = AudioSegment.from_wav(wav_path)
   ```

   Opens the WAV file from the given location and loads its audio data into memory.

2. **Set chunk duration**

   ```python
   interval = chunk_min * 60 * 1000
   ```

   Decides how long each chunk should be. Default is 2 minutes (120,000 milliseconds).

3. **Create an empty list**

   ```python
   chunks = []
   ```

   Used to store the locations of all the created audio chunks.

4. **Get folder and filename**

   ```python
   chunk_dir = os.path.dirname(wav_path)
   base_name = os.path.splitext(os.path.basename(wav_path))[0]
   ```

   Gets the folder location and original filename to save the chunks in the same folder with meaningful names.

5. **Split the audio**

   ```python
   for i, start in enumerate(range(0, len(audio), interval)):
       chunk = audio[start:start + interval]
   ```

   Loops through the complete audio and takes small slices of the specified duration.

   Example: A 10-minute audio becomes five 2-minute chunks.

6. **Create a filename for each chunk**

   ```python
   chunk_path = os.path.join(chunk_dir, f"{i}_chunk_{base_name}.wav")
   ```

   Creates a separate file path for each chunk.

7. **Save each chunk**

   ```python
   chunk.export(chunk_path, format="wav")
   ```

   Saves the sliced audio as a separate WAV file on the computer.

8. **Store the file location**

   ```python
   chunks.append(chunk_path)
   ```

   Adds the location of each saved audio file to the list.

9. **Return the result**
   ```python
   return chunks
   ```
   Returns a list containing the locations of all the created audio chunks.

### Important variables to remember

| Variable     | Meaning                                  |
| ------------ | ---------------------------------------- |
| `audio`      | Complete audio data loaded into memory   |
| `interval`   | Duration of each chunk in milliseconds   |
| `chunk`      | One sliced portion of the original audio |
| `chunk_path` | Location of the saved chunk              |
| `chunks`     | List of all saved chunk locations        |

### Final takeaway

**Original WAV file → Load audio → Divide into smaller pieces → Save each piece → Return their file locations.**

Remember: This function only splits audio. It does NOT convert audio into text. The audio chunks can later be passed to Whisper for transcription.
