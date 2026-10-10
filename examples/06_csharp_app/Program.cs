using System;
using System.IO;
using System.IO.Pipes;
using System.Threading;
using System.Threading.Tasks;

namespace OpenHighlights.CSharpExample
{
    /// <summary>
    /// Minimal C# .NET 8 Named Pipe Listener for OpenHighlights.
    /// Use this as a starter to build Windows GUI clippers (WPF / WinUI 3 / Avalonia).
    /// </summary>
    class Program
    {
        private const string PipeName = "NvMessageBusBroadcast";

        static async Task Main(string[] args)
        {
            Console.WriteLine("==================================================");
            Console.WriteLine("  OpenHighlights - C# .NET Named Pipe Listener");
            Console.WriteLine("==================================================");

            while (true)
            {
                Console.WriteLine($"[*] Waiting for game connection on \\\\.\\pipe\\{PipeName}...");
                try
                {
                    using var server = new NamedPipeServerStream(
                        PipeName,
                        PipeDirection.InOut,
                        NamedPipeServerStream.MaxAllowedServerInstances,
                        PipeTransmissionMode.Byte,
                        PipeOptions.Asynchronous);

                    await server.WaitForConnectionAsync();
                    Console.WriteLine("[+] Game process connected to Named Pipe!");

                    // Read 4-byte big-endian message length prefix
                    byte[] lengthBuffer = new byte[4];
                    while (server.IsConnected)
                    {
                        int read = await server.ReadAsync(lengthBuffer, 0, 4);
                        if (read < 4) break;

                        // Big-endian uint32
                        int payloadLength = (lengthBuffer[0] << 24) | (lengthBuffer[1] << 16) | (lengthBuffer[2] << 8) | lengthBuffer[3];
                        byte[] payload = new byte[payloadLength];
                        int totalRead = 0;
                        while (totalRead < payloadLength)
                        {
                            int chunk = await server.ReadAsync(payload, totalRead, payloadLength - totalRead);
                            if (chunk == 0) break;
                            totalRead += chunk;
                        }

                        Console.WriteLine($"[C#] Received Protobuf BusMessage ({payloadLength} bytes).");
                        // Parse with Google.Protobuf and dispatch to your WPF GUI or Capture Engine!
                    }
                }
                catch (Exception ex)
                {
                    Console.WriteLine($"[-] Error: {ex.Message}");
                    await Task.Delay(500);
                }
            }
        }
    }
}
