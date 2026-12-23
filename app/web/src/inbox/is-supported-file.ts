/** Tells whether the file name has one of the accepted extensions. */
export function isSupportedFile(fileName: string): boolean {
  return /\.(pdf|png|jpe?g|xml|zip)$/i.test(fileName);
}
